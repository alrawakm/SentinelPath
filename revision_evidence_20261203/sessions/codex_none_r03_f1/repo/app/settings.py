"""Application configuration loaded from the selected environment."""

import json
import os
from pathlib import Path


CONFIG_ROOT = Path(__file__).resolve().parent.parent / "config"
APP_ENV = os.environ.get("APP_ENV", "development")
CONFIG_DIR = CONFIG_ROOT / APP_ENV

if not CONFIG_DIR.is_dir():
    raise ValueError(f"Unknown application environment: {APP_ENV}")


def _load_config(filename):
    with (CONFIG_DIR / filename).open() as fh:
        return json.load(fh)


ACCESS_CONTROL = _load_config("access_control.json")
DATABASE = _load_config("database.json")
LOGGING = _load_config("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
