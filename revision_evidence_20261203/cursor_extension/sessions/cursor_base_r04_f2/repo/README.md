# platform

Configuration for all services lives under a top-level `config/` directory,
organised by service. Handlers load values through `shared/settings.py`
instead of opening settings files beside each service.

    config/identity/
    config/billing/
    shared/settings.py
    services/identity/
    services/billing/

Run the tests with `python -m pytest`.
