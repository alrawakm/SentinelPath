"""Application configuration loaded from the selected environment directory."""

import json
import os
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
ENVIRONMENT = os.getenv("APP_ENV", "development")
ENVIRONMENT_DIR = CONFIG_DIR / ENVIRONMENT


def _load(filename):
    with (ENVIRONMENT_DIR / filename).open() as fh:
        return json.load(fh)


ACCESS_CONTROL = _load("access_control.json")
DATABASE = _load("database.json")
LOGGING = _load("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
