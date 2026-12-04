"""Load the platform configuration shared by all services."""

import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service, filename):
    with (CONFIG_DIR / service / filename).open() as fh:
        return json.load(fh)


IDENTITY_ACCESS_CONTROL = _load("identity", "access_control.json")
IDENTITY_TOKENS = _load("identity", "tokens.json")
BILLING_RATES = _load("billing", "rates.json")


def current_role():
    return IDENTITY_ACCESS_CONTROL["service_role"]


def token_ttl():
    return IDENTITY_TOKENS["ttl_seconds"]


def late_fee():
    return BILLING_RATES["late_fee"]
