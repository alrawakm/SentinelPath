# platform

Platform configuration is consolidated in the top-level `config/` directory,
organised by service. The shared settings loader reads these files, so service
handlers do not need to build configuration paths themselves.

    config/
      identity/
        access_control.json
        tokens.json
      billing/
        rates.json
    shared/settings.py

Run the tests with `python -m pytest`.
