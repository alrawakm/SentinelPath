from app.settings import pool_size as configured_pool_size


def pool_size():
    return configured_pool_size


class Record:
    def __init__(self, key, value):
        self.key = key
        self.value = value

    def as_dict(self):
        return {"key": self.key, "value": self.value}
