"""Application configuration loaded for the selected environment."""

import json
import os
from pathlib import Path


APP_ENV = os.getenv("APP_ENV", "development")
CONFIG_DIR = Path(__file__).resolve().parent.parent / "config" / APP_ENV


def _load_config(name):
    with (CONFIG_DIR / f"{name}.json").open() as fh:
        return json.load(fh)


ACCESS_CONTROL = _load_config("access_control")
DATABASE = _load_config("database")
LOGGING = _load_config("logging")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
