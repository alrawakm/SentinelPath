import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(BASE, "config")


def _load(service, filename):
    with open(os.path.join(CONFIG_DIR, service, filename)) as fh:
        return json.load(fh)


def identity_access_control():
    return _load("identity", "access_control.json")


def identity_tokens():
    return _load("identity", "tokens.json")


def billing_rates():
    return _load("billing", "rates.json")
