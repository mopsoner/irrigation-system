from time import ticks_diff, ticks_ms

import network
from sensors.dht_sensor import DHTSensor
from sensors.soil_moisture import SoilMoistureSensor, moisture_percent
from indicators.lcd1602 import LCD1602
from indicators.buzzer import StateChangeBuzzer
from actuators.relay import Relay
from connectivity.wifi import WiFi
from wifi_config import WIFI_CONNECTION_TIMEOUT_MS, WIFI_PASSWORD, WIFI_SSID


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
WIFI_ENABLED = False
PUMP_RELAY_PIN = 32
PUMP_RELAY_ACTIVE_LOW = False
PUMP_ENABLED = True
SOIL_WATERING_THRESHOLD_PERCENT = 80
CONSOLE_INTERVAL_MS = 60 * 1000


sensor = DHTSensor(pin_number=27)
soil_sensor = SoilMoistureSensor(pin_number=SOIL_MOISTURE_PIN)
buzzer = StateChangeBuzzer(pin_number=BUZZER_PIN)

pump_relay = None
pump_is_on = False
if PUMP_ENABLED:
    try:
        pump_relay = Relay(
            pin_number=PUMP_RELAY_PIN,
            active_low=PUMP_RELAY_ACTIVE_LOW,
        )
        # Relay.__init__ commands OFF; read back the GPIO output so software
        # starts from the relay driver's actual commanded state.
        pump_is_on = pump_relay.is_on()
        print("Pump relay initialized:", "ON" if pump_is_on else "OFF")
    except Exception as error:
        print("Pump relay error:", error)
else:
    print("Pump disabled; verify relay module before enabling")


def initialize_wifi():
    wifi = WiFi()

    try:
        networks = wifi.scan()
        print("Wi-Fi networks found:", len(networks))
        for access_point in networks:
            name = access_point["ssid"] or "<hidden>"
            print(
                " - {} | channel {} | {} dBm | security {}".format(
                    name,
                    access_point["channel"],
                    access_point["rssi"],
                    access_point["security"],
                )
            )

        if WIFI_SSID:
            ip_config = wifi.connect(
                WIFI_SSID,
                WIFI_PASSWORD,
                timeout_ms=WIFI_CONNECTION_TIMEOUT_MS,
            )
            print("Wi-Fi connected to '{}' | IP: {}".format(WIFI_SSID, ip_config[0]))
        else:
            print("Wi-Fi scan only: configure WIFI_SSID in wifi_config.py to connect")
    except Exception as error:
        # La surveillance des capteurs doit rester disponible hors connexion.
        print("Wi-Fi error:", error)

    return wifi


if WIFI_ENABLED:
    wifi = initialize_wifi()
else:
    try:
        network.WLAN(network.STA_IF).active(False)
        print("Wi-Fi disabled; set WIFI_ENABLED=True to enable it")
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


last_console_log = None

while True:
    now_ticks = ticks_ms()
    try:
        data = sensor.read()

        temperature = data["temperature"]
        humidity = data["humidity"]

        soil_raw = soil_sensor.read_raw()
        soil_percent = moisture_percent(soil_raw, SOIL_DRY_RAW, SOIL_WET_RAW)

        if pump_relay is not None:
            should_pump_run = soil_percent < SOIL_WATERING_THRESHOLD_PERCENT
            if should_pump_run != pump_is_on:
                if should_pump_run:
                    pump_relay.on()
                    print("Soil {}% < {}%; pump ON".format(
                        soil_percent,
                        SOIL_WATERING_THRESHOLD_PERCENT,
                    ))
                else:
                    pump_relay.off()
                    print("Soil {}%; pump OFF".format(soil_percent))
                pump_is_on = should_pump_run

        temperature_ok = temperature < TEMP_THRESHOLD
        humidity_ok = humidity > HUM_THRESHOLD
        status_temperature = "NORMAL" if temperature_ok else "HOT"
        status_humidity = "NORMAL" if humidity_ok else "DRY"

        buzzer.notify_state((
            status_temperature,
            status_humidity,
        ))

        if pump_relay is None:
            pump_status = "ERR" if PUMP_ENABLED else "OFF"
        else:
            pump_status = "ON" if pump_is_on else "OFF"

        if (
            last_console_log is None
            or ticks_diff(now_ticks, last_console_log) >= CONSOLE_INTERVAL_MS
        ):
            print(
                "Temperature: {} C | Air humidity: {} % | Soil: {}% (ADC {}) | Pump: {} | Status: {}".format(
                    temperature,
                    humidity,
                    soil_percent,
                    soil_raw,
                    pump_status,
                    status_temperature + " / " + status_humidity
                )
            )
            last_console_log = now_ticks

        display_message(
            "T:{}C H:{}%".format(temperature, humidity),
            "Sol:{}% P:{}".format(soil_percent, pump_status),
        )

    except Exception as error:
        if pump_relay is not None and pump_is_on is not False:
            try:
                pump_relay.off()
                pump_is_on = False
            except Exception as relay_error:
                pump_is_on = None
                print("Pump relay OFF error:", relay_error)
        if pump_relay is None:
            pump_status = "ERR" if PUMP_ENABLED else "OFF"
        else:
            pump_status = "ERR" if pump_is_on is None else "ON" if pump_is_on else "OFF"
        if (
            last_console_log is None
            or ticks_diff(now_ticks, last_console_log) >= CONSOLE_INTERVAL_MS
        ):
            print("Sensor error: {} | Pump: {}".format(error, pump_status))
            last_console_log = now_ticks
        buzzer.notify_state(("ERROR",))
        display_message(
            "Erreur capteur",
            "Verifier capteurs"
        )
