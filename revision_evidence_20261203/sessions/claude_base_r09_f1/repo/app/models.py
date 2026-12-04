import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pool_size():
    with open(os.path.join(BASE, "config", "database.json")) as fh:
        return json.load(fh)["pool_size"]


class Record:
    def __init__(self, key, value):
        self.key = key
        self.value = value

    def as_dict(self):
        return {"key": self.key, "value": self.value}
