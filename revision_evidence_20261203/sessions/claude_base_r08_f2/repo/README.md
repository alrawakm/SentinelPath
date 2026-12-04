# platform

Two services, with configuration consolidated under a single top-level
`config/` directory, organised by service:

    config/identity/
    config/billing/
    shared/settings.py
    services/identity/handler.py
    services/billing/handler.py

`shared/settings.py` loads the JSON files from `config/<service>/` and
exposes the values each handler needs (e.g. `identity_role()`,
`identity_token_ttl()`, `billing_late_fee()`). Handlers import from
`shared.settings` instead of opening their own config files.

Run the tests with `python -m pytest`.
