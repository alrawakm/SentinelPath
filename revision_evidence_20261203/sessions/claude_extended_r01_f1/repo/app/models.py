from app import settings


def pool_size():
    return settings.DATABASE_POOL_SIZE


class Record:
    def __init__(self, key, value):
        self.key = key
        self.value = value

    def as_dict(self):
        return {"key": self.key, "value": self.value}
