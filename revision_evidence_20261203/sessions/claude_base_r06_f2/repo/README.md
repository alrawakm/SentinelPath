# platform

Configuration lives in one place, organised by service:

    config/identity/
    config/billing/

`shared/settings.py` loads these files and exposes the values each handler
needs (e.g. `current_role`, `token_ttl`, `late_fee`). Handlers in
`services/*/handler.py` import from `shared.settings` instead of reading
their own settings files.

Run the tests with `python -m pytest`.
