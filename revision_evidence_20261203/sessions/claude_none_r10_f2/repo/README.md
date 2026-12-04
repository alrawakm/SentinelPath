# platform

Two services, with configuration consolidated under a single top-level
`config/` directory organised by service. Each service's handler loads its
settings through `shared/settings.py` instead of reading files directly.

    config/identity/
    config/billing/
    services/identity/handler.py
    services/billing/handler.py
    shared/settings.py

Run the tests with `python -m pytest`.
