from services.identity.handler import current_role, token_ttl
from services.billing.handler import late_fee


def test_role():
    assert current_role() == "viewer"


def test_ttl():
    assert token_ttl() == 3600


def test_fee():
    assert late_fee() == 25
