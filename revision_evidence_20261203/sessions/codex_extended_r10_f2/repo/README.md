# platform

Configuration is centralized in the top-level `config/` directory and
organized by service. The shared settings module loads these files, so service
handlers do not need to build configuration paths themselves.

    config/
    ├── identity/
    │   ├── access_control.json
    │   └── tokens.json
    └── billing/
        └── rates.json

Handlers access configuration through:

    shared/settings.py

Run the tests with `python -m pytest`.
