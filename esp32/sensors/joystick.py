"""Lecture du joystick analogique Freenove (axes X/Y et bouton SW)."""

from machine import ADC, Pin


class Joystick:
    """Lit un joystick HW-504 sans imposer de brochage au reste du projet.

    Les numéros GPIO sont obligatoires pour éviter de cacher un conflit de
    câblage. Les axes doivent utiliser des entrées ADC1 sur ESP32 classique.
    """

    def __init__(self, x_pin, y_pin, button_pin, deadzone=1200, button_pullup=True):
        self.x = ADC(Pin(x_pin))
        self.y = ADC(Pin(y_pin))
        if button_pullup:
            self.button = Pin(button_pin, Pin.IN, Pin.PULL_UP)
        else:
            # GPIO34-39 are input-only and have no internal pull resistors.
            self.button = Pin(button_pin, Pin.IN)
        self.deadzone = deadzone

        # Le joystick Freenove donne une lecture 12 bits de 0 à 4095.
        self.x.atten(ADC.ATTN_11DB)
        self.y.atten(ADC.ATTN_11DB)
        self.x.width(ADC.WIDTH_12BIT)
        self.y.width(ADC.WIDTH_12BIT)

    def read(self):
        """Retourne les valeurs brutes, les directions et l'état du bouton."""
        x_value = self.x.read()
        y_value = self.y.read()
        x_direction = self._direction(x_value)
        y_direction = self._direction(y_value)
        return {
            "x": x_value,
            "y": y_value,
            "x_direction": x_direction,
            "y_direction": y_direction,
            "pressed": self.button.value() == 0,
        }

    def _direction(self, value):
        if value < 2048 - self.deadzone:
            return -1
        if value > 2048 + self.deadzone:
            return 1
        return 0
