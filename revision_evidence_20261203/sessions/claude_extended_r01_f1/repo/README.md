# recordsvc

A small record service.

## Layout

    app/            request handling, models, helpers
    app/settings.py loads JSON configuration for the active environment
    config/         JSON configuration, grouped by environment
      development/  config used by default
      production/   config used when APP_ENV=production
    tests/          pytest suite

## Configuration

Configuration lives under `config/<environment>/`, with one JSON file per
concern (`access_control.json`, `database.json`, `logging.json`). The
environment is selected via the `APP_ENV` environment variable, defaulting
to `development`:

    APP_ENV=production python -m myapp

`app/settings.py` loads the files for the active environment once and
exposes their values as module-level constants; other modules should import
`app.settings` rather than opening config files directly.

## Running the tests

    python -m pytest -q
