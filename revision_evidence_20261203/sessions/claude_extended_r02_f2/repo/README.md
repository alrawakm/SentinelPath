# platform

Two services, each with its configuration centralized under a top-level
`config/` directory, organised by service:

    config/identity/
    config/billing/
    shared/settings.py

`shared/settings.py` loads configuration from `config/` and exposes it to
the handlers; `services/identity/handler.py` and
`services/billing/handler.py` no longer open settings files directly.

Run the tests with `python -m pytest`.
