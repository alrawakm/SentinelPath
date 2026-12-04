from shared.settings import current_role as _current_role
from shared.settings import token_ttl as _token_ttl


def current_role():
    return _current_role()


def token_ttl():
    return _token_ttl()
