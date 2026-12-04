"""Shared access to the platform's service configuration."""

import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load_json(service: str, filename: str) -> dict:
    """Load one service configuration file from the central config directory."""
    with (CONFIG_DIR / service / filename).open(encoding="utf-8") as fh:
        return json.load(fh)


IDENTITY_ACCESS_CONTROL = _load_json("identity", "access_control.json")
IDENTITY_TOKENS = _load_json("identity", "tokens.json")
BILLING_RATES = _load_json("billing", "rates.json")
