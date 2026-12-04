# platform

Configuration for every service lives under a single top-level `config/`
directory, organised by service:

    config/identity/access_control.json
    config/identity/tokens.json
    config/billing/rates.json

`shared/settings.py` is the one place that knows how to load this
configuration. Service handlers (`services/identity/handler.py`,
`services/billing/handler.py`) import from it instead of opening settings
files themselves.

Run the tests with `python -m pytest`.
