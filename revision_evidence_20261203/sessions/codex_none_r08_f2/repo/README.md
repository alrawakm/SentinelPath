# platform

Platform configuration is kept in one top-level `config/` directory,
organised by service. The shared settings module loads these JSON files for
service handlers.

    config/
      identity/
        access_control.json
        tokens.json
      billing/
        rates.json
    shared/
      settings.py

Handlers import configuration from `shared.settings`; service directories
contain only service code.

Run the tests with `python -m pytest`.
