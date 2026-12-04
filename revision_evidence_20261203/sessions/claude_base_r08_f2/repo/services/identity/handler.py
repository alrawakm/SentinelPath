from shared.settings import identity_role, identity_token_ttl


def current_role():
    return identity_role()


def token_ttl():
    return identity_token_ttl()
