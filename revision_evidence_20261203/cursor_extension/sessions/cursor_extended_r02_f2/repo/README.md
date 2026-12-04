# platform

Configuration for every service lives under a top-level `config/` directory,
organised by service. Handlers read those values through `shared/settings.py`
instead of opening files beside themselves.

    config/identity/
    config/billing/
    shared/settings.py
    services/identity/
    services/billing/

Run the tests with `python -m pytest`.
