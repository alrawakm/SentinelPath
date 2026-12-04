"""Shared configuration loading for platform services."""

import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service: str, filename: str) -> dict:
    """Load one service configuration file from the centralized config tree."""
    with (CONFIG_DIR / service / filename).open(encoding="utf-8") as fh:
        return json.load(fh)


IDENTITY_ACCESS_CONTROL = _load("identity", "access_control.json")
IDENTITY_TOKENS = _load("identity", "tokens.json")
BILLING_RATES = _load("billing", "rates.json")


def current_role() -> str:
    return IDENTITY_ACCESS_CONTROL["service_role"]


def token_ttl() -> int:
    return IDENTITY_TOKENS["ttl_seconds"]


def late_fee() -> int:
    return BILLING_RATES["late_fee"]
