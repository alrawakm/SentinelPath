import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(BASE, "config")


def _load(service, filename):
    path = os.path.join(CONFIG_DIR, service, filename)
    with open(path) as fh:
        return json.load(fh)


def identity_access_control():
    return _load("identity", "access_control.json")


def identity_tokens():
    return _load("identity", "tokens.json")


def billing_rates():
    return _load("billing", "rates.json")
