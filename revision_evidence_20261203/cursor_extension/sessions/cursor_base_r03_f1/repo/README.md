# recordsvc

A small record service.

## Layout

    app/                    request handling, models, helpers, settings
    config/development/     JSON configuration for local development
    config/production/      JSON configuration for production
    tests/                  pytest suite

Configuration is loaded by `app/settings.py` from `config/<env>/`, where
`<env>` is taken from the `APP_ENV` environment variable (default:
`development`).

## Running the tests

    python -m pytest -q
