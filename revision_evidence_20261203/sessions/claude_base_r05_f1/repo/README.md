# recordsvc

A small record service.

## Layout

    app/                    request handling, models, helpers
    app/settings.py         loads configuration for the active environment
    config/development/     JSON configuration used by default
    config/production/      JSON configuration used when APP_ENV=production
    tests/                  pytest suite

## Configuration

All configuration is loaded through `app/settings.py`, which reads the JSON
files under `config/<APP_ENV>/` (`access_control.json`, `database.json`,
`logging.json`) and exposes the values as module-level constants. The
environment is selected with the `APP_ENV` environment variable, which
defaults to `development`:

    APP_ENV=production python -m myapp

No other module should open config files directly — import the values you
need from `app.settings` instead.

## Running the tests

    python -m pytest -q
