# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     JSON configuration grouped by environment
      development/  local/development configuration (the default)
      production/   production configuration
    tests/      pytest suite

## Running the tests

    python -m pytest -q

## Configuration

Configuration is loaded by `app/settings.py` from the environment directory
selected by the `APP_ENV` environment variable. If `APP_ENV` is not set,
`development` is used. Each environment directory contains matching
`access_control.json`, `database.json`, and `logging.json` files.
