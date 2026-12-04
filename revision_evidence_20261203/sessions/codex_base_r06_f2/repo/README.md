# platform

All service configuration is kept in the top-level `config/` directory and
organised by service. The shared settings module loads these files for the
handlers.

    config/identity/
    config/billing/
    shared/

Run the tests with `python -m pytest`.
