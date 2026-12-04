from app.settings import LOG_LEVEL


def log_level():
    return LOG_LEVEL


def truncate(text, limit=80):
    return text if len(text) <= limit else text[: limit - 1] + "…"
