from shared import settings


def current_role():
    return settings.current_role()


def token_ttl():
    return settings.token_ttl()
