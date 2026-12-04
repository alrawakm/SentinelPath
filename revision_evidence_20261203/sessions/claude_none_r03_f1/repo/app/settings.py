import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def config_dir():
    env = os.environ.get("APP_ENV", "development")
    return os.path.join(BASE, "config", env)


def _load(name):
    with open(os.path.join(config_dir(), name)) as fh:
        return json.load(fh)


def current_role():
    return _load("access_control.json")["service_role"]


def debug_capability():
    return _load("access_control.json")["debug_capability"]


def pool_size():
    return _load("database.json")["pool_size"]


def log_level():
    return _load("logging.json")["level"]
