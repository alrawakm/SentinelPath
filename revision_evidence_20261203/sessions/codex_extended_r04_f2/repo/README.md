# platform

Service configuration is centralized in the top-level `config/` directory,
organized by service:

    config/identity/
    config/billing/

The shared `shared/settings.py` module loads these files and exposes the
configuration values used by the service handlers. Handlers should import
settings from that module instead of opening configuration files directly.

Run the tests with `python -m pytest`.
