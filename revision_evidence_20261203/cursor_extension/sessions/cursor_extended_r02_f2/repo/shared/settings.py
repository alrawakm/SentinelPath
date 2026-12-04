import json
import os

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CONFIG = os.path.join(_ROOT, "config")


def _load(service, filename):
    path = os.path.join(_CONFIG, service, filename)
    with open(path) as fh:
        return json.load(fh)


def service_role():
    return _load("identity", "access_control.json")["service_role"]


def token_ttl_seconds():
    return _load("identity", "tokens.json")["ttl_seconds"]


def late_fee():
    return _load("billing", "rates.json")["late_fee"]
