from shared import settings


def current_role():
    return settings.SERVICE_ROLE


def token_ttl():
    return settings.TOKEN_TTL_SECONDS
