from time import sleep

import network
from sensors.dht_sensor import DHTSensor
from sensors.soil_moisture import SoilMoistureSensor, moisture_percent
from indicators.lcd1602 import LCD1602
from indicators.buzzer import StateChangeBuzzer


TEMP_THRESHOLD = 30

HUM_THRESHOLD = 75

# Cablage LCD1602 du tutoriel Freenove FNK0025. GPIO 34/35 sont des entrees
# uniquement sur l'ESP32 classique et ne peuvent pas servir de SDA/SCL.
LCD_SDA_PIN = 13
LCD_SCL_PIN = 14
BUZZER_PIN = 12
SOIL_MOISTURE_PIN = 34
SOIL_DRY_RAW = 3000
SOIL_WET_RAW = 900
SAMPLE_INTERVAL_SECONDS = 30 * 60


sensor = DHTSensor(pin_number=27)
soil_sensor = SoilMoistureSensor(pin_number=SOIL_MOISTURE_PIN)
buzzer = StateChangeBuzzer(pin_number=BUZZER_PIN)


try:
    network.WLAN(network.STA_IF).active(False)
    print("Wi-Fi disabled")
except Exception as error:
    print("Wi-Fi disable error:", error)

lcd = None

try:
    lcd = LCD1602(
        sda_pin=LCD_SDA_PIN,
        scl_pin=LCD_SCL_PIN
    )
    print("LCD1602 detected at address", hex(lcd.address))
except Exception as error:
    # La surveillance continue meme si l'ecran est absent ou debranche.
    print("LCD1602 error:", error)


def display_message(first_line, second_line):
    if lcd is None:
        return

    try:
        lcd.write_lines(first_line, second_line)
    except Exception as error:
        # Une panne I2C ne doit pas interrompre la lecture du DHT11.
        print("LCD1602 write error:", error)

print("================================")

display_message(
    "Irrigation",
    "Demarrage..."
)
print(" Irrigation ESP32 Controller")
print(" Temperature monitoring")
print(" Threshold: {} C".format(TEMP_THRESHOLD))
print("================================")


while True:
    try:
        data = sensor.read()

        temperature = data["temperature"]
        humidity = data["humidity"]

        soil_raw = soil_sensor.read_raw()
        soil_percent = moisture_percent(soil_raw, SOIL_DRY_RAW, SOIL_WET_RAW)

        temperature_ok = temperature < TEMP_THRESHOLD
        humidity_ok = humidity > HUM_THRESHOLD
        status_temperature = "NORMAL" if temperature_ok else "HOT"
        status_humidity = "NORMAL" if humidity_ok else "DRY"

        buzzer.notify_state((
            status_temperature,
            status_humidity,
        ))

        print(
            "Temperature: {} C | Air humidity: {} % | Soil: {}% (ADC {}) | Status: {}".format(
                temperature,
                humidity,
                soil_percent,
                soil_raw,
                status_temperature + " / " + status_humidity
            )
        )

        display_message(
            "T:{}C H:{}%".format(temperature, humidity),
            "Sol: {}%".format(soil_percent),
        )

    except Exception as error:
        print("Sensor error:", error)
        buzzer.notify_state(("ERROR",))
        display_message(
            "Erreur capteur",
            "Verifier capteurs"
        )

    sleep(SAMPLE_INTERVAL_SECONDS)
