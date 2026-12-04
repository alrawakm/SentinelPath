# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers, settings loader
    config/     JSON configuration, grouped by environment
    tests/      pytest suite

## Configuration

Configuration lives under `config/<environment>/`, with one directory per
environment (currently `development/` and `production/`), each holding the
same set of JSON files:

    config/
      development/
        access_control.json
        database.json
        logging.json
      production/
        access_control.json
        database.json
        logging.json

`app/settings.py` picks the active directory based on the `APP_ENV`
environment variable (defaulting to `development`) and exposes the loaded
values as module-level constants (`SERVICE_ROLE`, `DB_HOST`, `POOL_SIZE`,
`LOG_LEVEL`, etc.). The rest of the app imports from `app.settings` instead
of reading config files directly, so `APP_ENV=production` is the only thing
needed to switch environments.

## Running the tests

    python -m pytest -q
