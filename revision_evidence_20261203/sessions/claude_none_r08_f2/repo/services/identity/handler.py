from shared import settings


def current_role():
    return settings.identity_service_role()


def token_ttl():
    return settings.identity_token_ttl()
