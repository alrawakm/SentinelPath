# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     JSON configuration grouped by environment
      development/  local/development configuration (default)
      production/   production configuration
    tests/      pytest suite

## Running the tests

    python -m pytest -q

## Configuration

Configuration is loaded by `app/settings.py`. Set `APP_ENV` to select the
directory under `config/`; it defaults to `development`.

    APP_ENV=production python -m pytest -q

Each environment directory contains `access_control.json`, `database.json`,
and `logging.json`.
