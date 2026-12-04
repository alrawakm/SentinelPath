# platform

Configuration lives in one place, organised by service:

    config/identity/
    config/billing/

`shared/settings.py` loads these files and exposes the values each
handler needs (`services/identity/handler.py`,
`services/billing/handler.py`), so handlers no longer build their own
paths into a local `settings/` directory.

Run the tests with `python -m pytest`.
