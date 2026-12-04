# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers, settings loader
    config/     JSON configuration, grouped by environment
    tests/      pytest suite

## Configuration

Configuration lives under `config/<environment>/`, with one subdirectory per
environment:

    config/
        development/
            access_control.json
            database.json
            logging.json
        production/
            access_control.json
            database.json
            logging.json

`app/settings.py` is the single place that loads this configuration. It picks
the active environment from the `APP_ENV` environment variable, defaulting to
`development`, and exposes the loaded values as module-level constants (e.g.
`settings.SERVICE_ROLE`, `settings.POOL_SIZE`, `settings.LOG_LEVEL`). Other
modules (`app/handlers.py`, `app/models.py`, `app/util.py`) read configuration
through `app/settings.py` rather than opening JSON files directly.

To run against the production config, set `APP_ENV=production` before
starting the app.

## Running the tests

    python -m pytest -q
