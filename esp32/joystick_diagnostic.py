"""Diagnostic autonome du joystick sur la carte ESP32."""

from time import sleep

from sensors.joystick import Joystick


# Valeurs de l'exemple Freenove pour les axes. Choisir un GPIO libre pour SW.
# GPIO14 est le SW dans l'exemple, mais le projet l'utilise déjà pour le SCL
# du LCD. Ne pas le conserver si le LCD reste branché.
JOYSTICK_X_PIN = 36
JOYSTICK_Y_PIN = 39
JOYSTICK_BUTTON_PIN = 32

joystick = Joystick(
    x_pin=JOYSTICK_X_PIN,
    y_pin=JOYSTICK_Y_PIN,
    button_pin=JOYSTICK_BUTTON_PIN,
)

print("Test joystick HW-504. Ctrl-C pour quitter.")
while True:
    state = joystick.read()
    print(
        "X={} Y={} direction=({}, {}) bouton={}".format(
            state["x"], state["y"], state["x_direction"],
            state["y_direction"], "APPUYE" if state["pressed"] else "relache",
        )
    )
    sleep(0.2)
