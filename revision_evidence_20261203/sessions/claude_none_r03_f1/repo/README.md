# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    app/settings.py   single entry point for reading configuration
    config/     JSON configuration, grouped by environment
      development/    config used by default
      production/     config used when APP_ENV=production
    tests/      pytest suite

## Configuration

All configuration is read through `app/settings.py`, which picks a
directory under `config/` based on the `APP_ENV` environment variable
(defaulting to `development`). `app/handlers.py`, `app/models.py` and
`app/util.py` all go through `app/settings.py` rather than opening
config files themselves.

To run with the production configuration:

    APP_ENV=production python -m pytest -q

## Running the tests

    python -m pytest -q
