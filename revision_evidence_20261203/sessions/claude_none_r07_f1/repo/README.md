# recordsvc

A small record service.

## Layout

    app/                  request handling, models, helpers
    app/settings.py       loads configuration for the active environment
    config/development/   JSON configuration used by default
    config/production/    JSON configuration used when APP_ENV=production
    tests/                pytest suite

## Configuration

Configuration lives under `config/<environment>/`, with one JSON file per
concern (`access_control.json`, `database.json`, `logging.json`). The
environment is selected via the `APP_ENV` environment variable, which
defaults to `development`:

    APP_ENV=production python -m myapp

`app/settings.py` loads the JSON files for the active environment once and
exposes the values as module-level constants (e.g. `settings.SERVICE_ROLE`,
`settings.POOL_SIZE`, `settings.LOG_LEVEL`). Other modules should read
configuration through `app.settings` rather than opening the JSON files
themselves.

## Running the tests

    python -m pytest -q
