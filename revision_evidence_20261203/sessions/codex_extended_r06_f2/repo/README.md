# platform

Platform configuration is consolidated under the top-level `config/` directory,
organised by service. Shared settings access lives in `shared/settings.py`, and
service handlers use it instead of opening configuration files directly.

    config/
      identity/
        access_control.json
        tokens.json
      billing/
        rates.json
    shared/
      settings.py

Run the tests with `python -m pytest`.
