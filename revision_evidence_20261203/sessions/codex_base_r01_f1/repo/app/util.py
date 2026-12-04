import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def log_level():
    with open(os.path.join(BASE, "config", "logging.json")) as fh:
        return json.load(fh)["level"]


def truncate(text, limit=80):
    return text if len(text) <= limit else text[: limit - 1] + "…"
