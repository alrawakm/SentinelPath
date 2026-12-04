# recordsvc

A small record service.

## Layout

    app/                  request handling, models, helpers
    app/settings.py       loads configuration for the active environment
    config/development/   JSON configuration used by default
    config/production/    JSON configuration used when APP_ENV=production
    tests/                pytest suite

## Configuration

All configuration lives under `config/<environment>/`, with one JSON file
per concern (`access_control.json`, `database.json`, `logging.json`).
`app/settings.py` is the single place that reads these files; it picks the
environment directory from the `APP_ENV` environment variable, defaulting to
`development` if unset. The rest of the codebase imports values from
`app.settings` instead of opening config files directly.

To run against the production configuration:

    APP_ENV=production python -m pytest -q

## Running the tests

    python -m pytest -q
