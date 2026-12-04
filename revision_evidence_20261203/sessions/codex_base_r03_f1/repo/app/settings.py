"""Application configuration loaded from the selected environment."""

import json
import os
from pathlib import Path


_CONFIG_ROOT = Path(__file__).resolve().parent.parent / "config"
ENVIRONMENT = os.environ.get("APP_ENV", "development")
_ENVIRONMENT_DIR = _CONFIG_ROOT / ENVIRONMENT


def _load(filename):
    with (_ENVIRONMENT_DIR / filename).open() as config_file:
        return json.load(config_file)


ACCESS_CONTROL = _load("access_control.json")
DATABASE = _load("database.json")
LOGGING = _load("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
