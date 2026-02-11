import platform
import re
import shutil
import subprocess
from dataclasses import dataclass
from typing import List


class VibranceError(RuntimeError):
    """Raised when digital vibrance cannot be adjusted."""


@dataclass
class DisplayOutput:
    name: str
    connected: bool


class IntelVibranceController:
    """Controls digital vibrance on Linux (xrandr) and Windows (gamma ramp)."""

    SATURATION_PROPERTY = "Saturation"

    def __init__(self) -> None:
        self._system = platform.system()

    def ensure_supported_environment(self) -> None:
        if self._system not in {"Linux", "Windows"}:
            raise VibranceError(
                "This app currently supports Linux (xrandr) and Windows. "
                f"Detected platform: {self._system}."
            )

        if self._system == "Linux" and shutil.which("xrandr") is None:
            raise VibranceError(
                "xrandr is not installed or not available in PATH. "
                "Install xrandr and run the app in an X11 session."
            )

    def list_outputs(self) -> List[DisplayOutput]:
        self.ensure_supported_environment()
        if self._system == "Windows":
            # Windows gamma changes are applied globally to the active display device context.
            return [DisplayOutput(name="Primary Display", connected=True)]

        result = subprocess.run(
            ["xrandr", "--query"],
            check=True,
            capture_output=True,
            text=True,
        )
        outputs: List[DisplayOutput] = []
        for line in result.stdout.splitlines():
            match = re.match(r"^(\S+)\s+(connected|disconnected)", line)
            if match:
                outputs.append(
                    DisplayOutput(
                        name=match.group(1), connected=match.group(2) == "connected"
                    )
                )
        return outputs

    def get_connected_outputs(self) -> List[str]:
        return [output.name for output in self.list_outputs() if output.connected]

    def output_supports_saturation(self, output: str) -> bool:
        self.ensure_supported_environment()
        if self._system == "Windows":
            return True

        result = subprocess.run(
            ["xrandr", "--verbose"],
            check=True,
            capture_output=True,
            text=True,
        )
        sections = result.stdout.split(f"{output} connected")
        if len(sections) < 2:
            return False
        next_section = sections[1]
        block = next_section.split("\n\n", maxsplit=1)[0]
        return self.SATURATION_PROPERTY in block

    def set_vibrance(self, output: str, value: int) -> None:
        self.ensure_supported_environment()
        if not 0 <= value <= 100:
            raise ValueError("Vibrance value must be between 0 and 100.")

        if self._system == "Windows":
            self._apply_windows_vibrance(value)
            return

        if not self.output_supports_saturation(output):
            raise VibranceError(
                f"Display output '{output}' does not expose a Saturation property via xrandr."
            )

        saturation_value = self._map_percentage_to_saturation(value)
        subprocess.run(
            [
                "xrandr",
                "--output",
                output,
                "--set",
                self.SATURATION_PROPERTY,
                str(saturation_value),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    def _apply_windows_vibrance(self, value: int) -> None:
        try:
            import ctypes
        except Exception as exc:  # noqa: BLE001
            raise VibranceError(f"Failed to load Windows display APIs: {exc}") from exc

        user32 = ctypes.windll.user32
        gdi32 = ctypes.windll.gdi32

        hdc = user32.GetDC(0)
        if not hdc:
            raise VibranceError("Failed to get display device context on Windows.")

        # Build RGB gamma ramp (3 channels × 256 entries).
        # This is a practical vibrance-like effect for Windows when direct saturation APIs
        # are unavailable through generic drivers.
        ramp_type = ctypes.c_ushort * (3 * 256)
        ramp = ramp_type()

        factor = self._map_percentage_to_windows_factor(value)
        for i in range(256):
            normalized = i / 255.0
            corrected = min(max(normalized ** (1.0 / factor), 0.0), 1.0)
            gamma_value = int(corrected * 65535.0)
            ramp[i] = gamma_value
            ramp[256 + i] = gamma_value
            ramp[512 + i] = gamma_value

        success = gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp))
        user32.ReleaseDC(0, hdc)

        if not success:
            raise VibranceError(
                "Windows rejected gamma-ramp update. Try running the app as administrator "
                "or disable HDR/third-party color tools."
            )

    @staticmethod
    def _map_percentage_to_windows_factor(value: int) -> float:
        # 50% => neutral. <50 reduces intensity slightly, >50 boosts intensity.
        if value == 50:
            return 1.0
        if value < 50:
            return max(0.6, value / 50.0)
        return 1.0 + ((value - 50) / 50.0) * 0.8

    @staticmethod
    def _map_percentage_to_saturation(value: int) -> int:
        """
        Map UI percentage [0..100] to a driver-style saturation range [0..200].
        100 => baseline saturation of 100.
        """
        if value <= 50:
            return int(value * 2)
        return int(100 + (value - 50) * 2)
