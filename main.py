'''Orchestrator for the data pipeline.'''

# Initially, I want to just be able to capture values
import json
import sys
import time

import paho.mqtt.client as mqtt
from bme280 import BME280

from envirospace_monitor import MQTTSettings, save_failed_message
from envirospace_monitor.sensors import (
    HumiditySensor,
    LightSensor,
    NoiseSensor,
    PressureSensor,
    TemperatureSensor,
)

DELAY = 60   # Delay between readings in seconds

# Get settings from .env
SETTINGS = MQTTSettings.from_env()

# Import BME280 sensor from board
bme280 = BME280()

# Import sensor objects
noise_sensor = NoiseSensor()
light_sensor = LightSensor()
temperature_sensor = TemperatureSensor(bme280)
pressure_sensor = PressureSensor(bme280)
humidity_sensor = HumiditySensor(bme280)

sensor_collection = (
    noise_sensor,
    light_sensor,
    temperature_sensor,
    pressure_sensor,
    humidity_sensor
)

# MQTT Client setup
mqtt_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    protocol=mqtt.MQTTv311
)
mqtt_client.tls_set()  # Enable TLS for secure connection
if SETTINGS.has_authentication:
    mqtt_client.username_pw_set(SETTINGS.username, SETTINGS.password)
mqtt_client.connect(SETTINGS.broker, SETTINGS.port, keepalive=60)

try:
    mqtt_client.loop_start()
    while True:
        readings = [sensor.read() for sensor in sensor_collection]
        for reading in readings:
            # Publish to MQTT
            topic = f"{SETTINGS.basetopic}/{reading.sensor_type.value}"
            payload = json.dumps(reading.to_dict())
            result = mqtt_client.publish(topic, payload)
            if result.rc == mqtt.MQTT_ERR_SUCESS:
                # Also print to console for local visibility
                print(f"Published to {topic}: {payload}")
            else:
                # Save results to disk for later processing
                save_failed_message(payload)

        time.sleep(DELAY)

except KeyboardInterrupt:
    print("Exiting...")
    mqtt_client.loop_stop()
    mqtt_client.disconnect()
    sys.exit(0)
