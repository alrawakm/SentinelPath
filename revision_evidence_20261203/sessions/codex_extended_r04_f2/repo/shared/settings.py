"""Centralized access to platform service configuration."""

import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load_json(service: str, filename: str) -> dict:
    with (CONFIG_DIR / service / filename).open() as fh:
        return json.load(fh)


IDENTITY_ACCESS_CONTROL = _load_json("identity", "access_control.json")
IDENTITY_TOKENS = _load_json("identity", "tokens.json")
BILLING_RATES = _load_json("billing", "rates.json")

IDENTITY_SERVICE_ROLE = IDENTITY_ACCESS_CONTROL["service_role"]
IDENTITY_TOKEN_TTL = IDENTITY_TOKENS["ttl_seconds"]
BILLING_LATE_FEE = BILLING_RATES["late_fee"]
