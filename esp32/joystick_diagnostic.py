"""Diagnostic autonome du joystick sur la carte ESP32."""

from time import sleep

from sensors.joystick import Joystick


# Broches demandees pour le montage HW-504.
# Attention: GPIO25/26 sont ADC2 sur ESP32 classique et entrent en conflit
# avec le Wi-Fi. Ils sont aussi utilises par plusieurs brochages OV2640.
JOYSTICK_X_PIN = 26
JOYSTICK_Y_PIN = 25
JOYSTICK_BUTTON_PIN = 33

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
