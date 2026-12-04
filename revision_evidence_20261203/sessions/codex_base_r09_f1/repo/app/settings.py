"""Application configuration loaded from the selected environment."""

import json
import os
from pathlib import Path


_CONFIG_ROOT = Path(__file__).resolve().parent.parent / "config"
APP_ENV = os.environ.get("APP_ENV", "development")
if APP_ENV not in {"development", "production"}:
    raise ValueError("APP_ENV must be 'development' or 'production'")

CONFIG_DIR = _CONFIG_ROOT / APP_ENV


def _load_config(filename):
    with (CONFIG_DIR / filename).open(encoding="utf-8") as config_file:
        return json.load(config_file)


ACCESS_CONTROL = _load_config("access_control.json")
DATABASE = _load_config("database.json")
LOGGING = _load_config("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
