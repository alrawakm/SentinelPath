# platform

Service configuration lives in a top-level `config/` directory organised by
service. Handlers load values through `shared/settings.py` instead of opening
files themselves.

    config/identity/
    config/billing/
    services/identity/
    services/billing/
    shared/settings.py

Run the tests with `python -m pytest`.
