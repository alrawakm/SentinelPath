# platform

Two services, with configuration centralized under a top-level `config/`
directory organised by service. Handlers load their settings through
`shared/settings.py` instead of reading files themselves.

    config/identity/
    config/billing/
    shared/settings.py
    services/identity/handler.py
    services/billing/handler.py

Run the tests with `python -m pytest`.
