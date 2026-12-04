# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     JSON configuration grouped by environment
    tests/      pytest suite

Configuration is selected with the `APP_ENV` environment variable, which
defaults to `development`:

    config/
        development/  local development configuration
        production/   production configuration

Each environment contains `access_control.json`, `database.json`, and
`logging.json`. The application loads these files through `app/settings.py`.

## Running the tests

    python -m pytest -q
