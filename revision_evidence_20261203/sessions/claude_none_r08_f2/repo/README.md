# platform

Configuration lives in one place, organised by service:

    config/identity/
    config/billing/

`shared/settings.py` loads this configuration and exposes the values each
service's handler needs. Handlers in `services/*/handler.py` call into
`shared/settings.py` rather than reading files themselves.

Run the tests with `python -m pytest`.
