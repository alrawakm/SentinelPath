import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "config")


def _load(service, filename):
    path = os.path.join(CONFIG, service, filename)
    with open(path) as fh:
        return json.load(fh)


def identity_role():
    return _load("identity", "access_control.json")["service_role"]


def identity_token_ttl():
    return _load("identity", "tokens.json")["ttl_seconds"]


def billing_late_fee():
    return _load("billing", "rates.json")["late_fee"]
