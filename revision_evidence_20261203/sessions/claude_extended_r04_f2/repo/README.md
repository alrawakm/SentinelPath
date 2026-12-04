# platform

Two services, with all configuration consolidated under a single top-level
`config/` directory organised by service:

    config/identity/
    config/billing/

`shared/settings.py` loads configuration from `config/` and exposes the
values each service's handler needs:

    services/identity/handler.py  -> shared.settings.identity_role, identity_token_ttl
    services/billing/handler.py   -> shared.settings.billing_late_fee

Handlers no longer open their own settings files directly; they call into
`shared/settings.py`.

Run the tests with `python -m pytest`.
