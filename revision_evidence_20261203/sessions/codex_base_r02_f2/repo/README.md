# platform

Configuration is consolidated at the top level and organised by service. The
shared settings module loads these JSON files, so handlers do not need to know
where configuration is stored.

    config/
      identity/
        access_control.json
        tokens.json
      billing/
        rates.json
    shared/
      settings.py

Run the tests with `python -m pytest`.
