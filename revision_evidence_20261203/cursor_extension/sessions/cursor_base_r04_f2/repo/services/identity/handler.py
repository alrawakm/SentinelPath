from shared.settings import identity_access_control, identity_tokens


def current_role():
    return identity_access_control()["service_role"]


def token_ttl():
    return identity_tokens()["ttl_seconds"]
