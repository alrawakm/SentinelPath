"""Central access to platform service configuration."""

import json
from functools import lru_cache
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


@lru_cache(maxsize=None)
def _load(service, filename):
    """Load one JSON settings file from the central configuration directory."""
    with (CONFIG_DIR / service / filename).open() as settings_file:
        return json.load(settings_file)


def current_role():
    return _load("identity", "access_control.json")["service_role"]


def token_ttl():
    return _load("identity", "tokens.json")["ttl_seconds"]


def late_fee():
    return _load("billing", "rates.json")["late_fee"]
