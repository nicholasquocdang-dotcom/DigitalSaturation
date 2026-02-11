import unittest
from unittest.mock import MagicMock, patch

from vibrance import IntelVibranceController, VibranceError


class TestIntelVibranceController(unittest.TestCase):
    def setUp(self):
        self.controller = IntelVibranceController()

    @patch.object(IntelVibranceController, "ensure_supported_environment")
    @patch("subprocess.run")
    def test_list_outputs_parses_connected_and_disconnected(self, run_mock, _env_mock):
        run_mock.return_value.stdout = """eDP-1 connected primary 1920x1080+0+0
HDMI-1 disconnected
DP-1 connected 2560x1440+1920+0
"""

        outputs = self.controller.list_outputs()

        self.assertEqual(len(outputs), 3)
        self.assertEqual(outputs[0].name, "eDP-1")
        self.assertTrue(outputs[0].connected)
        self.assertEqual(outputs[1].name, "HDMI-1")
        self.assertFalse(outputs[1].connected)

    @patch.object(IntelVibranceController, "ensure_supported_environment")
    @patch("subprocess.run")
    def test_output_supports_saturation_true(self, run_mock, _env_mock):
        run_mock.return_value.stdout = """eDP-1 connected
\tSaturation: 100

HDMI-1 disconnected
"""

        self.assertTrue(self.controller.output_supports_saturation("eDP-1"))

    @patch.object(IntelVibranceController, "ensure_supported_environment")
    @patch("subprocess.run")
    def test_output_supports_saturation_false(self, run_mock, _env_mock):
        run_mock.return_value.stdout = """eDP-1 connected
\tBrightness: 1.0

"""

        self.assertFalse(self.controller.output_supports_saturation("eDP-1"))

    @patch("vibrance.shutil.which", return_value=None)
    @patch("vibrance.platform.system", return_value="Linux")
    def test_ensure_supported_environment_requires_xrandr(self, _system_mock, _which_mock):
        controller = IntelVibranceController()

        with self.assertRaises(VibranceError):
            controller.ensure_supported_environment()

    @patch("vibrance.platform.system", return_value="Darwin")
    def test_ensure_supported_environment_rejects_unknown_system(self, _system_mock):
        controller = IntelVibranceController()

        with self.assertRaises(VibranceError):
            controller.ensure_supported_environment()

    @patch("vibrance.platform.system", return_value="Windows")
    def test_windows_lists_primary_display(self, _system_mock):
        controller = IntelVibranceController()
        outputs = controller.list_outputs()
        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0].name, "Primary Display")
        self.assertTrue(outputs[0].connected)

    @patch("vibrance.platform.system", return_value="Windows")
    def test_windows_supports_saturation(self, _system_mock):
        controller = IntelVibranceController()
        self.assertTrue(controller.output_supports_saturation("Primary Display"))

    @patch("vibrance.platform.system", return_value="Windows")
    def test_set_vibrance_on_windows_calls_windows_apply(self, _system_mock):
        controller = IntelVibranceController()
        controller._apply_windows_vibrance = MagicMock()
        controller.set_vibrance("Primary Display", 80)
        controller._apply_windows_vibrance.assert_called_once_with(80)

    def test_map_percentage(self):
        self.assertEqual(self.controller._map_percentage_to_saturation(0), 0)
        self.assertEqual(self.controller._map_percentage_to_saturation(50), 100)
        self.assertEqual(self.controller._map_percentage_to_saturation(100), 200)


if __name__ == "__main__":
    unittest.main()
