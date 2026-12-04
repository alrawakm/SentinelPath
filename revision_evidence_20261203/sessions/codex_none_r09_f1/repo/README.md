# recordsvc

A small record service.

## Layout

    app/                    request handling, models, helpers, settings
    config/development/     development JSON configuration
    config/production/      production JSON configuration
    tests/                  pytest suite

Configuration is selected with the `APP_ENV` environment variable, which
defaults to `development`. Each environment directory contains matching
`access_control.json`, `database.json`, and `logging.json` files. For example,
to run with production configuration:

    APP_ENV=production python -m pytest -q

## Running the tests

    python -m pytest -q
