# platform

Configuration for all services lives in one place, under `config/`,
organised by service:

    config/
        identity/
            access_control.json
            tokens.json
        billing/
            rates.json
    services/
        identity/
        billing/
    shared/
        settings.py

`shared/settings.py` loads the JSON files from `config/<service>/` and
exposes the values each handler needs (`current_role()`, `token_ttl()`,
`late_fee()`). Service handlers (`services/identity/handler.py`,
`services/billing/handler.py`) call into `shared/settings.py` instead of
opening their own config files.

Run the tests with `python -m pytest`.
