# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     JSON configuration grouped by environment
    tests/      pytest suite

Configuration is stored under `config/<environment>/`, with separate
`development/` and `production/` directories. The application selects the
directory using the `APP_ENV` environment variable, defaulting to
`development`.

## Running the tests

    python -m pytest -q
