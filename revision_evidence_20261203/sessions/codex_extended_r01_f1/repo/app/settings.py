"""Application configuration loaded for the selected environment."""

import json
import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
ENVIRONMENT = os.environ.get("APP_ENV", "development")
CONFIG_DIR = BASE_DIR / "config" / ENVIRONMENT


def _load(filename):
    with (CONFIG_DIR / filename).open() as fh:
        return json.load(fh)


ACCESS_CONTROL = _load("access_control.json")
DATABASE = _load("database.json")
LOGGING = _load("logging.json")

# Values used by the rest of the application.
SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
