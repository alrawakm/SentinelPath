# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     JSON configuration grouped by environment
    tests/      pytest suite

Configuration is selected with the `APP_ENV` environment variable, which
defaults to `development`. Each environment directory contains matching
`access_control.json`, `database.json`, and `logging.json` files. For example:

    config/
        development/
        production/

The application loads the selected files centrally through `app/settings.py`.

## Running the tests

    python -m pytest -q
