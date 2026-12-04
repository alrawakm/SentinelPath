"""Load platform configuration from the top-level config directory."""

import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service, filename):
    """Load one JSON settings file for a service."""
    with (CONFIG_DIR / service / filename).open() as fh:
        return json.load(fh)


def current_role():
    return _load("identity", "access_control.json")["service_role"]


def token_ttl():
    return _load("identity", "tokens.json")["ttl_seconds"]


def late_fee():
    return _load("billing", "rates.json")["late_fee"]
