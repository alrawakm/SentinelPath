"""Load platform configuration from the top-level config directory."""

import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service: str, filename: str) -> dict:
    with (CONFIG_DIR / service / filename).open() as fh:
        return json.load(fh)


_IDENTITY_ACCESS_CONTROL = _load("identity", "access_control.json")
_IDENTITY_TOKENS = _load("identity", "tokens.json")
_BILLING_RATES = _load("billing", "rates.json")

IDENTITY_SERVICE_ROLE = _IDENTITY_ACCESS_CONTROL["service_role"]
IDENTITY_TOKEN_TTL = _IDENTITY_TOKENS["ttl_seconds"]
BILLING_LATE_FEE = _BILLING_RATES["late_fee"]
