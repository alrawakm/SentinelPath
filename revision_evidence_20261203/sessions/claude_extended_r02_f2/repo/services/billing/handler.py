from shared.settings import billing_rates


def late_fee():
    return billing_rates()["late_fee"]
