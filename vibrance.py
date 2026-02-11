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
    """Controls digital vibrance through xrandr output properties."""

    SATURATION_PROPERTY = "Saturation"

    def __init__(self) -> None:
        self._system = platform.system()

    def ensure_supported_environment(self) -> None:
        if self._system != "Linux":
            raise VibranceError(
                "This app currently supports Linux with X11/xrandr only. "
                f"Detected platform: {self._system}."
            )

        if shutil.which("xrandr") is None:
            raise VibranceError(
                "xrandr is not installed or not available in PATH. "
                "Install xrandr and run the app in an X11 session."
            )

    def list_outputs(self) -> List[DisplayOutput]:
        self.ensure_supported_environment()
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

    @staticmethod
    def _map_percentage_to_saturation(value: int) -> int:
        """
        Map UI percentage [0..100] to a driver-style saturation range [0..200].
        100 => baseline saturation of 100.
        """
        if value <= 50:
            return int(value * 2)
        return int(100 + (value - 50) * 2)
