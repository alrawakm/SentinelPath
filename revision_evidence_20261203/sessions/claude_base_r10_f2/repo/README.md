# platform

Two services, each with a handler under `services/<name>/handler.py`.
Configuration lives in one place, organised by service, and is loaded
through `shared/settings.py`:

    config/identity/
    config/billing/
    shared/settings.py

Handlers import the values they need from `shared.settings` instead of
reading files themselves.

Run the tests with `python -m pytest`.
