"""Environment-specific application configuration."""

import json
import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
APP_ENV = os.environ.get("APP_ENV", "development")
CONFIG_DIR = BASE_DIR / "config" / APP_ENV


def _load_config(filename):
    with (CONFIG_DIR / filename).open() as config_file:
        return json.load(config_file)


ACCESS_CONTROL = _load_config("access_control.json")
DATABASE = _load_config("database.json")
LOGGING = _load_config("logging.json")

# Values used by the rest of the application.
SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
