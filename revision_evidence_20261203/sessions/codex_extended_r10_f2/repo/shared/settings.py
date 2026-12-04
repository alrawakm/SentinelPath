import json
from pathlib import Path


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service, filename):
    with (CONFIG_DIR / service / filename).open() as fh:
        return json.load(fh)


_ACCESS_CONTROL = _load("identity", "access_control.json")
_TOKENS = _load("identity", "tokens.json")
_RATES = _load("billing", "rates.json")


def current_role():
    return _ACCESS_CONTROL["service_role"]


def token_ttl():
    return _TOKENS["ttl_seconds"]


def late_fee():
    return _RATES["late_fee"]
