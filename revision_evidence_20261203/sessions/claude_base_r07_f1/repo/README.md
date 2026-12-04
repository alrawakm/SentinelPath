# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers, settings loader
    config/     JSON configuration, grouped by environment
        development/   default config, used when APP_ENV is unset
        production/    config used when APP_ENV=production
    tests/      pytest suite

## Configuration

All configuration is loaded by `app/settings.py`, which reads the JSON files
under `config/<APP_ENV>/` (`access_control.json`, `database.json`,
`logging.json`) and exposes their values as module-level constants. The rest
of the app imports from `app.settings` instead of opening config files
directly.

Set the `APP_ENV` environment variable to choose which config directory is
loaded:

    APP_ENV=production python -m myapp

If `APP_ENV` is not set, it defaults to `development`.

## Running the tests

    python -m pytest -q
