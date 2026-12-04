import json
import os
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
ENVIRONMENT = os.environ.get("APP_ENV", "development")
ENV_CONFIG_DIR = CONFIG_DIR / ENVIRONMENT


def _load_config(filename):
    with (ENV_CONFIG_DIR / filename).open() as config_file:
        return json.load(config_file)


ACCESS_CONTROL = _load_config("access_control.json")
DATABASE = _load_config("database.json")
LOGGING = _load_config("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]
