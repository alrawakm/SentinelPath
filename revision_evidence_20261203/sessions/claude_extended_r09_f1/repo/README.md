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
concern (`access_control.json`, `database.json`, `logging.json`). The active
environment is selected by the `APP_ENV` environment variable, which
defaults to `development`:

    APP_ENV=production python -m myapp

`app/settings.py` is the single place that reads these files; `app/handlers.py`,
`app/models.py`, and `app/util.py` import the values they need from it instead
of opening config files directly.

## Running the tests

    python -m pytest -q
