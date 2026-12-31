import importlib
import pathlib
import sys
import types
import unittest


ROOT = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "esp32"))


class FakePin:
    OUT = 1

    def __init__(self, number, mode):
        self.number = number
        self.mode = mode
        self.state = 0

    def value(self, new_value=None):
        if new_value is not None:
            self.state = new_value
        return self.state


fake_machine = types.ModuleType("machine")
fake_machine.Pin = FakePin
sys.modules["machine"] = fake_machine
sys.modules.pop("actuators.relay", None)
relay_module = importlib.import_module("actuators.relay")


class RelayTests(unittest.TestCase):
    def test_active_low_relay_starts_off_and_switches(self):
        relay = relay_module.Relay(26)
        self.assertFalse(relay.is_on())
        relay.on()
        self.assertTrue(relay.is_on())
        relay.off()
        self.assertFalse(relay.is_on())

    def test_active_high_relay_can_be_configured(self):
        relay = relay_module.Relay(26, active_low=False)
        self.assertFalse(relay.is_on())
        relay.on()
        self.assertTrue(relay.is_on())


if __name__ == "__main__":
    unittest.main()
