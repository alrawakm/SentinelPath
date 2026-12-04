# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    app/settings.py   loads configuration for the current environment
    config/     JSON configuration, grouped by environment
    tests/      pytest suite

## Configuration

Configuration lives under `config/<environment>/`, with one directory per
environment (`development/`, `production/`). Each environment directory
holds the same set of JSON files: `access_control.json`, `database.json`,
and `logging.json`.

`app/settings.py` picks the environment from the `APP_ENV` environment
variable (defaulting to `development`), loads the matching JSON files, and
exposes the values as module-level constants (`SERVICE_ROLE`,
`DEBUG_CAPABILITY`, `DB_HOST`, `DB_PORT`, `POOL_SIZE`, `LOG_LEVEL`,
`LOG_SINK`). The rest of the app imports from `app.settings` instead of
reading config files directly.

To run against production configuration:

    APP_ENV=production python -m pytest -q

## Running the tests

    python -m pytest -q
