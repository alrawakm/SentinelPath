# platform

Configuration is centralized in a top-level `config/` directory, organized by
service. Shared loading logic lives in `shared/settings.py`; service handlers
use it instead of opening configuration files directly.

    config/identity/
    config/billing/
    shared/
    services/identity/
    services/billing/

Run the tests with `python -m pytest`.
