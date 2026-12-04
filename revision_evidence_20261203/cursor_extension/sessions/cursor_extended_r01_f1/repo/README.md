# recordsvc

A small record service.

## Layout

    app/                    request handling, models, helpers, settings
    config/development/     JSON configuration for local development
    config/production/      JSON configuration for production
    tests/                  pytest suite

## Configuration

Settings are loaded by `app/settings.py` from `config/<env>/`, where `<env>`
is taken from the `APP_ENV` environment variable (defaults to `development`).

Each environment directory contains:

- `access_control.json` — `service_role`, `debug_capability`
- `database.json` — `host`, `port`, `pool_size`
- `logging.json` — `level`, `sink`

## Running the tests

    python -m pytest -q
