# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers, settings
    config/     JSON configuration grouped by environment
      development/
      production/
    tests/      pytest suite

## Configuration

Configuration lives under `config/<environment>/`, selected by the `APP_ENV`
environment variable (defaults to `development`). `app/settings.py` loads the
JSON files for that environment and exposes the values used by the rest of the
application:

- `access_control.json` — `service_role`, `debug_capability`
- `database.json` — `host`, `port`, `pool_size`
- `logging.json` — `level`, `sink`

## Running the tests

    python -m pytest -q
