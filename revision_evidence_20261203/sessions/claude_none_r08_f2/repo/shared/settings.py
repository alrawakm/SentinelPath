import json
import os

CONFIG_ROOT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config"
)


def _load(service, filename):
    path = os.path.join(CONFIG_ROOT, service, filename)
    with open(path) as fh:
        return json.load(fh)


def identity_service_role():
    return _load("identity", "access_control.json")["service_role"]


def identity_token_ttl():
    return _load("identity", "tokens.json")["ttl_seconds"]


def billing_late_fee():
    return _load("billing", "rates.json")["late_fee"]
