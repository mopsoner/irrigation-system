"""Lecture analogique du capteur capacitif de sol HW-390."""

from machine import ADC, Pin


def moisture_percent(raw_value, dry_raw, wet_raw):
    """Convertit la lecture brute en pourcentage avec deux points calibres."""
    if dry_raw == wet_raw:
        raise ValueError("Les valeurs de calibration seche et humide doivent differer")

    percentage = (raw_value - dry_raw) * 100 / (wet_raw - dry_raw)
    if percentage <= 0:
        return 0
    if percentage >= 100:
        return 100
    return int(percentage + 0.5)


class SoilMoistureSensor:
    """Lit la sortie analogique AOUT sur une entrée ADC de l'ESP32."""

    def __init__(self, pin_number=34):
        self.adc = ADC(Pin(pin_number))
        self.adc.atten(ADC.ATTN_11DB)
        self.adc.width(ADC.WIDTH_12BIT)

    def read_raw(self):
        """Retourne une lecture brute comprise entre 0 et 4095."""
        return self.adc.read()

    def read_percent(self, dry_raw, wet_raw):
        """Retourne le pourcentage estime depuis les valeurs calibrees."""
        return moisture_percent(self.read_raw(), dry_raw, wet_raw)
