# platform

Platform configuration is kept in one top-level `config/` directory, organised
by service. The shared settings module is the single access point used by the
handlers.

    config/
      identity/
        access_control.json
        tokens.json
      billing/
        rates.json
    shared/
      settings.py

Run the tests with `python -m pytest`.
