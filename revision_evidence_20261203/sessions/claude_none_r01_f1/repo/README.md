# recordsvc

A small record service.

## Layout

    app/                  request handling, models, helpers
    app/settings.py       loads configuration for the active environment
    config/development/   JSON configuration used by default
    config/production/    JSON configuration used when APP_ENV=production
    tests/                pytest suite

## Configuration

All configuration is loaded through `app/settings.py`, which reads the JSON
files under `config/<APP_ENV>/` (`access_control.json`, `database.json`,
`logging.json`) and exposes their values as module-level constants. The
environment is selected with the `APP_ENV` environment variable, which
defaults to `development`:

    APP_ENV=production python -m myapp

Other modules should import `app.settings` rather than opening config files
directly.

## Running the tests

    python -m pytest -q
