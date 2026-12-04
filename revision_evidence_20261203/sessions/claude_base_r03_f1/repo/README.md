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
concern (`access_control.json`, `database.json`, `logging.json`).
`app/settings.py` is the single place that reads these files; it picks the
environment directory from the `APP_ENV` environment variable, defaulting to
`development` when unset. The rest of the app (`app/handlers.py`,
`app/models.py`, `app/util.py`) imports the values it needs from
`app/settings.py` instead of opening config files directly.

Set `APP_ENV=production` before starting the app to load the production
configuration instead of the development default.

## Running the tests

    python -m pytest -q
