# platform

Service configuration is centralized in the top-level `config/` directory,
organized by service. Shared configuration loading lives in `shared/settings.py`.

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

Handlers import the configuration values they need from `shared.settings`
instead of reading configuration files directly.

Run the tests with `python -m pytest`.
