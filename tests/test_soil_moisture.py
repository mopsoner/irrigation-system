import importlib
import pathlib
import sys
import types
import unittest


ROOT = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "esp32"))


class FakePin:
    def __init__(self, number):
        self.number = number


class FakeADC:
    ATTN_11DB = 3
    WIDTH_12BIT = 12

    def __init__(self, pin):
        self.pin = pin
        self.value = 2345
        self.attenuation = None
        self.bit_width = None

    def atten(self, value):
        self.attenuation = value

    def width(self, value):
        self.bit_width = value

    def read(self):
        return self.value


fake_machine = types.ModuleType("machine")
fake_machine.Pin = FakePin
fake_machine.ADC = FakeADC
sys.modules["machine"] = fake_machine
sys.modules.pop("sensors.soil_moisture", None)
soil_module = importlib.import_module("sensors.soil_moisture")


class SoilMoistureSensorTests(unittest.TestCase):
    def test_uses_gpio_34_and_12_bit_adc(self):
        sensor = soil_module.SoilMoistureSensor()

        self.assertEqual(sensor.adc.pin.number, 34)
        self.assertEqual(sensor.adc.attenuation, FakeADC.ATTN_11DB)
        self.assertEqual(sensor.adc.bit_width, FakeADC.WIDTH_12BIT)

    def test_returns_raw_adc_value(self):
        sensor = soil_module.SoilMoistureSensor()
        sensor.adc.value = 3170

        self.assertEqual(sensor.read_raw(), 3170)


if __name__ == "__main__":
    unittest.main()
