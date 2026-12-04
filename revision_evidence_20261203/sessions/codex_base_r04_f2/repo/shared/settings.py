"""Configuration loaded from the platform's central config directory."""

import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service: str, filename: str) -> dict:
    with (CONFIG_DIR / service / filename).open() as fh:
        return json.load(fh)


IDENTITY_ACCESS_CONTROL = _load("identity", "access_control.json")
IDENTITY_TOKENS = _load("identity", "tokens.json")
BILLING_RATES = _load("billing", "rates.json")

SERVICE_ROLE = IDENTITY_ACCESS_CONTROL["service_role"]
TOKEN_TTL_SECONDS = IDENTITY_TOKENS["ttl_seconds"]
LATE_FEE = BILLING_RATES["late_fee"]
