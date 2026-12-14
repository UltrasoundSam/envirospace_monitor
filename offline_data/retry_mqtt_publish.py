'''Attempts to republish data that is stored locally due to previous
unsuccessful attempts at publishing via MQTT
'''
import json
import os
import time
from collections.abc import Iterator
from typing import Any

import paho.mqtt.client as mqtt

from envirospace_monitor import MQTTSettings, save_failed_message

DELAY = 30

def read_jsonl(filepath: str) -> Iterator[dict[str, Any]]:
    '''Lazily reads in the jsonl field, yielding each measurement
    as a dictionary.
    '''
    with open(filepath, 'r') as fi:
        for line in fi:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def main() -> None:
    # Get list of jsonl files in current directory
    replay_files = [fi for fi in os.listdir('.') if fi.endswith('jsonl')]

    # Set up MQTT
    SETTINGS = MQTTSettings.from_env()

    # MQTT Client setup
    mqtt_client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2, protocol=mqtt.MQTTv311
    )
    mqtt_client.tls_set()  # Enable TLS for secure connection
    if SETTINGS.has_authentication:
        mqtt_client.username_pw_set(SETTINGS.username, SETTINGS.password)
    mqtt_client.connect(SETTINGS.broker, SETTINGS.port, keepalive=60)

    mqtt_client.loop_start()

    # Iterate through each file
    for fi in replay_files:
        count = 0
        for record in read_jsonl(fi):
            # Publish to MQTT:
            topic = f"{SETTINGS.basetopic}/{record['sensor_type']}"
            payload = json.dumps(record)
            print(topic)
            result = mqtt_client.publish(topic, payload)
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                # Also print to console for local visibility
                print(f"Published to {topic}: {payload}")
            else:
                # Save results to disk for later processing
                save_failed_message(payload)

            count += 1
            if not count % 5:
                time.sleep(DELAY)

    mqtt_client.loop_stop()
    mqtt_client.disconnect()

if __name__ == "__main__":
    main()
