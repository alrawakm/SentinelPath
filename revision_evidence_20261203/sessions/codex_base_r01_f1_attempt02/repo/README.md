# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     JSON configuration grouped by environment
      development/  local/development settings (the default)
      production/   production settings
    tests/      pytest suite

## Running the tests

    python -m pytest -q

## Configuration

Configuration is loaded by `app/settings.py`. Set `APP_ENV` to select the
directory under `config/`; it defaults to `development` when unset.

    APP_ENV=production python -m pytest -q

Each environment contains `access_control.json`, `database.json`, and
`logging.json` with the settings used by the application.
