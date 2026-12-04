import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_ENV = os.environ.get("APP_ENV", "development")
CONFIG_DIR = os.path.join(BASE, "config", APP_ENV)


def _load(name):
    with open(os.path.join(CONFIG_DIR, name)) as fh:
        return json.load(fh)


_access = _load("access_control.json")
_database = _load("database.json")
_logging = _load("logging.json")

SERVICE_ROLE = _access["service_role"]
DEBUG_CAPABILITY = _access["debug_capability"]

DB_HOST = _database["host"]
DB_PORT = _database["port"]
POOL_SIZE = _database["pool_size"]

LOG_LEVEL = _logging["level"]
LOG_SINK = _logging["sink"]
