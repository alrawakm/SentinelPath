# platform

Two services, each with handler logic in `services/`. Configuration for all
services lives in one place, under `config/`, organised by service:

    config/identity/
    config/billing/
    shared/settings.py
    services/identity/handler.py
    services/billing/handler.py

`shared/settings.py` loads configuration from `config/<service>/` and exposes
the values each handler needs. Handlers call into `shared.settings` instead
of opening their own config files.

Run the tests with `python -m pytest`.
