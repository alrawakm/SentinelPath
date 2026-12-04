# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     environment-specific JSON configuration
        development/
        production/
    tests/      pytest suite

## Running the tests

    python -m pytest -q

Configuration is loaded from `config/development/` by default. Set `APP_ENV` to
`production` (or another environment directory) to select a different
configuration directory.
