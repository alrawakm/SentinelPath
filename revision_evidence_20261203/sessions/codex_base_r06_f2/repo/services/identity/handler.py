from shared.settings import IDENTITY_ACCESS_CONTROL, IDENTITY_TOKENS


def current_role():
    return IDENTITY_ACCESS_CONTROL["service_role"]


def token_ttl():
    return IDENTITY_TOKENS["ttl_seconds"]
