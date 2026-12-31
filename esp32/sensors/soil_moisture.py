"""Lecture analogique du capteur capacitif de sol HW-390."""

from machine import ADC, Pin


class SoilMoistureSensor:
    """Lit la sortie analogique AOUT sur une entrée ADC de l'ESP32."""

    def __init__(self, pin_number=34):
        self.adc = ADC(Pin(pin_number))
        self.adc.atten(ADC.ATTN_11DB)
        self.adc.width(ADC.WIDTH_12BIT)

    def read_raw(self):
        """Retourne une lecture brute comprise entre 0 et 4095."""
        return self.adc.read()
