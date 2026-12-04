# platform

Platform configuration is kept in one top-level `config/` directory, organised
by service. Shared configuration loading lives in `shared/settings.py`, and
service handlers use it instead of opening configuration files directly.

    config/
      identity/
        access_control.json
        tokens.json
      billing/
        rates.json
    shared/

Run the tests with `python -m pytest`.
