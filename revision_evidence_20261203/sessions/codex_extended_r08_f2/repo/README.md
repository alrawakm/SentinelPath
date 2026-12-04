# platform

Platform configuration is consolidated in the top-level `config/` directory,
organised by service:

    config/identity/
    config/billing/

The shared `shared/settings.py` module loads these files and exposes the
configuration values used by the service handlers. Handlers should use this
module rather than opening configuration files directly.

    services/identity/handler.py
    services/billing/handler.py
    shared/

Run the tests with `python -m pytest`.
