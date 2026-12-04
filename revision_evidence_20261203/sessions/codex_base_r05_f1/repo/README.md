# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     JSON configuration grouped by environment
        development/  local development configuration (default)
        production/   production configuration
    tests/      pytest suite

## Running the tests

    python -m pytest -q

## Configuration

The application loads JSON files from `config/development/` by default. Set
`APP_ENV` to select another environment directory, for example:

    APP_ENV=production python -m pytest -q

Each environment contains `access_control.json`, `database.json`, and
`logging.json`. Configuration is loaded centrally by `app/settings.py`.
