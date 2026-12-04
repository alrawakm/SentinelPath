# platform

Platform configuration is kept in one top-level `config/` directory, organised
by service. The shared settings module loads these files for the handlers.

    config/
      identity/
        access_control.json
        tokens.json
      billing/
        rates.json
    services/
      identity/handler.py
      billing/handler.py
    shared/

Handlers access configuration through `shared/settings.py`; they do not build
paths to configuration files themselves.

Run the tests with `python -m pytest`.
