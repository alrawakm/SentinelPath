import json
import os
from pathlib import Path


BASE = Path(__file__).resolve().parent.parent
ENVIRONMENT = os.environ.get("APP_ENV", "development")
CONFIG_DIR = BASE / "config" / ENVIRONMENT


def _load(filename):
    with (CONFIG_DIR / filename).open() as fh:
        return json.load(fh)


ACCESS_CONTROL = _load("access_control.json")
DATABASE = _load("database.json")
LOGGING = _load("logging.json")

SERVICE_ROLE = ACCESS_CONTROL["service_role"]
POOL_SIZE = DATABASE["pool_size"]
LOG_LEVEL = LOGGING["level"]

# Lowercase aliases make the values convenient to consume as settings while
# retaining the grouped dictionaries for callers that need other keys.
service_role = SERVICE_ROLE
pool_size = POOL_SIZE
log_level = LOG_LEVEL
