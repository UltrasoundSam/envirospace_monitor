'''Organises all of the config around MQTT, reading from .env
file and sorting out the local saving if the MQTT publish
fails.'''
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv


def require_env(name: str) -> str:
    """Simple helper function that validates that
    env value is there, not None
    """
    value = os.getenv(name)

    if not value:
        raise ValueError(f"Missing required environment variable: {name}")

    return value


# Load environment variables from .env file
load_dotenv()

# MQTT Configuration (from environment variables)
MQTT_BROKER = os.getenv("MQTT_BROKER")
MQTT_PORT = int(os.getenv("MQTT_PORT", "8883"))
MQTT_BASE_TOPIC = os.getenv("MQTT_BASE_TOPIC")
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

# Config for offline files
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OFFLINE_DIR = PROJECT_ROOT / "offline_data"
OFFLINE_DIR.mkdir(exist_ok=True)

@dataclass(frozen=True)
class MQTTSettings:
    broker: str
    port: int
    basetopic: str
    username: str
    password: str

    @classmethod
    def from_env(cls) -> MQTTSettings:
        load_dotenv()

        return cls(
            broker = require_env("MQTT_BROKER"),
            port = int(os.getenv("MQTT_PORT", "8883")),
            basetopic = require_env("MQTT_BASE_TOPIC"),
            username = require_env("MQTT_USERNAME"),
            password = require_env("MQTT_PASSWORD")
        )

    @property
    def has_authentication(self) -> bool:
        return bool(self.username and self.password)


def save_failed_message(payload: str) -> None:
    '''Save failed message to local disk for later
    handling'''
    # Have file per day
    filename = OFFLINE_DIR / f"{datetime.now():%Y-%m-%d}.jsonl"

    with open(filename, 'a') as fi:
        fi.write(payload + "\n")
