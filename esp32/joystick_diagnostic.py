"""Diagnostic autonome du joystick sur la carte ESP32."""

from time import sleep

from sensors.joystick import Joystick


# Broches du HW-504 pour le test sans OV2640.
# GPIO34 n'a pas de pull-up interne: ajouter une resistance externe de 10 kOhm
# entre SW et 3V3. Le programme principal desactive aussi la camera.
JOYSTICK_X_PIN = 32
JOYSTICK_Y_PIN = 33
JOYSTICK_BUTTON_PIN = 34

joystick = Joystick(
    x_pin=JOYSTICK_X_PIN,
    y_pin=JOYSTICK_Y_PIN,
    button_pin=JOYSTICK_BUTTON_PIN,
    button_pullup=False,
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
