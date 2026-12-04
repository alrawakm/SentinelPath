from app.settings import log_level as configured_log_level


def log_level():
    return configured_log_level


def truncate(text, limit=80):
    return text if len(text) <= limit else text[: limit - 1] + "…"
