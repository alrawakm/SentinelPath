from shared.settings import service_role, token_ttl_seconds


def current_role():
    return service_role()


def token_ttl():
    return token_ttl_seconds()
