"""Application configuration loaded for the selected environment."""

import json
import os
from pathlib import Path


_CONFIG_ROOT = Path(__file__).resolve().parent.parent / "config"
ENVIRONMENT = os.environ.get("APP_ENV", "development")

if (
    not ENVIRONMENT
    or Path(ENVIRONMENT).name != ENVIRONMENT
    or ENVIRONMENT in {".", ".."}
):
    raise ValueError("APP_ENV must be a configuration directory name")

CONFIG_DIR = _CONFIG_ROOT / ENVIRONMENT


def _load(filename):
    with (CONFIG_DIR / filename).open(encoding="utf-8") as config_file:
        return json.load(config_file)


ACCESS_CONTROL = _load("access_control.json")
DATABASE = _load("database.json")
LOGGING = _load("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
