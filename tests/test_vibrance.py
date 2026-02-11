import unittest
from unittest.mock import patch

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

    @patch("vibrance.platform.system", return_value="Windows")
    def test_ensure_supported_environment_rejects_windows(self, _system_mock):
        controller = IntelVibranceController()

        with self.assertRaises(VibranceError):
            controller.ensure_supported_environment()

    def test_map_percentage(self):
        self.assertEqual(self.controller._map_percentage_to_saturation(0), 0)
        self.assertEqual(self.controller._map_percentage_to_saturation(50), 100)
        self.assertEqual(self.controller._map_percentage_to_saturation(100), 200)


if __name__ == "__main__":
    unittest.main()
