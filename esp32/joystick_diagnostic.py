"""Diagnostic autonome du joystick sur la carte ESP32."""

from time import sleep

from sensors.joystick import Joystick


# Broches demandees pour le montage HW-504.
# Attention: GPIO25 est ADC2 sur ESP32 classique et peut entrer en conflit
# avec le Wi-Fi. GPIO25 et GPIO32 peuvent aussi etre utilises par l'OV2640.
JOYSTICK_X_PIN = 25
JOYSTICK_Y_PIN = 33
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
