# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     environment-specific JSON configuration
    tests/      pytest suite

Configuration is grouped by environment. The available environments are
`development/` and `production/`, each containing `access_control.json`,
`database.json`, and `logging.json`. The application loads the development
configuration by default; set `APP_ENV` to select another environment.

## Running the tests

    python -m pytest -q
