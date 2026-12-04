from shared.settings import BILLING_RATES


def late_fee():
    return BILLING_RATES["late_fee"]
