from shared.settings import IDENTITY_SERVICE_ROLE, IDENTITY_TOKEN_TTL


def current_role():
    return IDENTITY_SERVICE_ROLE


def token_ttl():
    return IDENTITY_TOKEN_TTL
