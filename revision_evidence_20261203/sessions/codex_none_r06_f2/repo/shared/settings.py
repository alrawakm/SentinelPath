"""Load service configuration from the platform's shared config directory."""

import json
from pathlib import Path


_CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service, filename):
    with (_CONFIG_DIR / service / filename).open() as config_file:
        return json.load(config_file)


def current_role():
    return _load("identity", "access_control.json")["service_role"]


def token_ttl():
    return _load("identity", "tokens.json")["ttl_seconds"]


def late_fee():
    return _load("billing", "rates.json")["late_fee"]
