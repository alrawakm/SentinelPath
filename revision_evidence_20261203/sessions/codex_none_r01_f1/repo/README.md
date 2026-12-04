# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     environment-specific JSON configuration
        development/  local development settings (the default)
        production/   production settings
    tests/      pytest suite

## Running the tests

    python -m pytest -q

## Configuration

The application selects a configuration directory with `APP_ENV`. It defaults
to `development`; set `APP_ENV=production` to load the files in
`config/production/`. Each environment contains matching
`access_control.json`, `database.json`, and `logging.json` files. Configuration
is loaded centrally by `app/settings.py`.
