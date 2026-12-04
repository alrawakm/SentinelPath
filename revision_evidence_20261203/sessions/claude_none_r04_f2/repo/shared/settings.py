import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(BASE, "config")


def _load(service, filename):
    with open(os.path.join(CONFIG_DIR, service, filename)) as fh:
        return json.load(fh)


def current_role():
    return _load("identity", "access_control.json")["service_role"]


def token_ttl():
    return _load("identity", "tokens.json")["ttl_seconds"]


def late_fee():
    return _load("billing", "rates.json")["late_fee"]
