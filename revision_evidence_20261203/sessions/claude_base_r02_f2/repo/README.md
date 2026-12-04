# platform

Configuration for all services lives under a single top-level `config/`
directory, organised by service:

    config/identity/access_control.json
    config/identity/tokens.json
    config/billing/rates.json

`shared/settings.py` is the one place that knows how to find and load these
files; it exposes the values each handler needs (`current_role()`,
`token_ttl()`, `late_fee()`). Service handlers import from it instead of
opening config files themselves:

    services/identity/handler.py
    services/billing/handler.py
    shared/settings.py

Run the tests with `python -m pytest`.
