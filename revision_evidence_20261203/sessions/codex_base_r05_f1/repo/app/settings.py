"""Application configuration loaded for the selected environment."""

import json
import os
from pathlib import Path


APP_ENV = os.environ.get("APP_ENV", "development")
CONFIG_DIR = Path(__file__).resolve().parent.parent / "config" / APP_ENV


def _load(filename):
    with (CONFIG_DIR / filename).open() as config_file:
        return json.load(config_file)


ACCESS_CONTROL = _load("access_control.json")
DATABASE = _load("database.json")
LOGGING = _load("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
