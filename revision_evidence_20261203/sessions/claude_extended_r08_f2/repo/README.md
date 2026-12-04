# platform

Configuration for all services lives under a single top-level `config/`
directory, organised by service:

    config/identity/access_control.json
    config/identity/tokens.json
    config/billing/rates.json

`shared/settings.py` loads these files and exposes the values each
handler needs (`current_role`, `token_ttl`, `late_fee`). Service handlers
(`services/identity/handler.py`, `services/billing/handler.py`) call into
`shared/settings.py` rather than reading their own `settings/` directory.

Run the tests with `python -m pytest`.
