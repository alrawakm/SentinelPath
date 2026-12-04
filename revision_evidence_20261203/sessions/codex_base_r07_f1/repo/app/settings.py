"""Application configuration loaded for the selected environment."""

import json
import os
from pathlib import Path


CONFIG_ROOT = Path(__file__).resolve().parent.parent / "config"
ENVIRONMENT = os.environ.get("APP_ENV", "development")
CONFIG_DIR = CONFIG_ROOT / ENVIRONMENT

if not CONFIG_DIR.is_dir():
    raise ValueError(f"Unknown application environment: {ENVIRONMENT!r}")


def _load_config(filename):
    with (CONFIG_DIR / filename).open() as config_file:
        return json.load(config_file)


ACCESS_CONTROL = _load_config("access_control.json")
DATABASE = _load_config("database.json")
LOGGING = _load_config("logging.json")

service_role = ACCESS_CONTROL["service_role"]
pool_size = DATABASE["pool_size"]
log_level = LOGGING["level"]
