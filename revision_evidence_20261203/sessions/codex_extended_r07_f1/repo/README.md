# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     environment-specific JSON configuration
    tests/      pytest suite

Configuration is selected with the `APP_ENV` environment variable, which
defaults to `development`. The available environments are stored in
`config/development/` and `config/production/`; each contains the same
configuration files and keys.

## Running the tests

    python -m pytest -q
