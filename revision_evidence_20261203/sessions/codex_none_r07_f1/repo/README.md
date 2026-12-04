# recordsvc

A small record service.

## Layout

    app/                    request handling, models, helpers, settings
    config/development/    development JSON configuration
    config/production/     production JSON configuration
    tests/                  pytest suite

Configuration is selected with the `APP_ENV` environment variable. It defaults
to `development`; set it to `production` to load the files from
`config/production/`.

## Running the tests

    python -m pytest -q
