# platform

Platform configuration is centralized in the top-level `config/` directory,
organized by service. The shared settings module loads these files for the
service handlers.

    config/identity/
    config/billing/
    shared/

Handlers should import their configuration values from `shared.settings`
instead of opening configuration files directly.

Run the tests with `python -m pytest`.
