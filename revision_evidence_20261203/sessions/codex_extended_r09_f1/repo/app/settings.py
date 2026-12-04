"""Application configuration loaded from the selected environment."""

import json
import os
from pathlib import Path


_CONFIG_DIR = (
    Path(__file__).resolve().parent.parent
    / "config"
    / os.environ.get("APP_ENV", "development")
)


def _load_config(filename):
    with (_CONFIG_DIR / filename).open() as config_file:
        return json.load(config_file)


_ACCESS_CONTROL = _load_config("access_control.json")
_DATABASE = _load_config("database.json")
_LOGGING = _load_config("logging.json")

SERVICE_ROLE = _ACCESS_CONTROL["service_role"]
POOL_SIZE = _DATABASE["pool_size"]
LOG_LEVEL = _LOGGING["level"]
