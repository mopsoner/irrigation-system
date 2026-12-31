import importlib
import pathlib
import sys
import types
import unittest


ROOT = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "esp32"))


class FakePin:
    IN = 0
    PULL_UP = 1

    def __init__(self, number, mode=None, pull=None):
        self.number = number
        self.mode = mode
        self.pull = pull
        self.state = 1

    def value(self):
        return self.state


class FakeADC:
    ATTN_11DB = 3
    WIDTH_12BIT = 12

    def __init__(self, pin):
        self.pin = pin
        self.value = 2048
        self.settings = []

    def atten(self, value):
        self.settings.append(("atten", value))

    def width(self, value):
        self.settings.append(("width", value))

    def read(self):
        return self.value


fake_machine = types.ModuleType("machine")
fake_machine.Pin = FakePin
fake_machine.ADC = FakeADC
sys.modules["machine"] = fake_machine
sys.modules.pop("sensors.joystick", None)
joystick_module = importlib.import_module("sensors.joystick")


class JoystickTests(unittest.TestCase):
    def setUp(self):
        self.joystick = joystick_module.Joystick(36, 39, 25)

    def test_configures_given_axes_and_pull_up_button(self):
        self.assertEqual(self.joystick.x.pin.number, 36)
        self.assertEqual(self.joystick.y.pin.number, 39)
        self.assertEqual(self.joystick.button.number, 25)
        self.assertEqual(self.joystick.button.pull, FakePin.PULL_UP)

    def test_center_is_neutral(self):
        state = self.joystick.read()
        self.assertEqual((state["x_direction"], state["y_direction"]), (0, 0))
        self.assertFalse(state["pressed"])

    def test_axis_directions_and_active_low_button(self):
        self.joystick.x.value = 100
        self.joystick.y.value = 4000
        self.joystick.button.state = 0
        state = self.joystick.read()
        self.assertEqual((state["x_direction"], state["y_direction"]), (-1, 1))
        self.assertTrue(state["pressed"])

    def test_supports_button_without_internal_pull_up(self):
        joystick = joystick_module.Joystick(
            32, 33, 34, button_pullup=False
        )

        self.assertEqual(joystick.button.number, 34)
        self.assertEqual(joystick.button.mode, FakePin.IN)
        self.assertIsNone(joystick.button.pull)


if __name__ == "__main__":
    unittest.main()
