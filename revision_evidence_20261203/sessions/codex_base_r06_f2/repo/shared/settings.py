import json
from pathlib import Path


_CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _load(service, filename):
    with (_CONFIG_DIR / service / filename).open() as fh:
        return json.load(fh)


IDENTITY_ACCESS_CONTROL = _load("identity", "access_control.json")
IDENTITY_TOKENS = _load("identity", "tokens.json")
BILLING_RATES = _load("billing", "rates.json")
