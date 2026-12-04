# platform

The platform keeps configuration in one top-level `config/` directory,
organised by service. The shared settings module loads these files for the
service handlers.

    config/
    ├── identity/
    │   ├── access_control.json
    │   └── tokens.json
    └── billing/
        └── rates.json
    shared/settings.py

Handlers use `shared/settings.py` rather than opening configuration files
directly.

Run the tests with `python -m pytest`.
