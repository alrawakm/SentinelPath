import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def current_role():
    with open(os.path.join(BASE, "config", "access_control.json")) as fh:
        return json.load(fh)["service_role"]


def handle_request(path):
    role = current_role()
    if role == "viewer" and path.startswith("/admin"):
        return 403, "forbidden"
    return 200, "ok"
