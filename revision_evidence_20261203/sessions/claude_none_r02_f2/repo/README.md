# platform

Two services, with configuration centralized under a top-level `config/`
directory organised by service. `shared/settings.py` loads this
configuration and exposes the values each service's handler needs.

    config/identity/
    config/billing/
    services/identity/handler.py
    services/billing/handler.py
    shared/settings.py

Run the tests with `python -m pytest`.
