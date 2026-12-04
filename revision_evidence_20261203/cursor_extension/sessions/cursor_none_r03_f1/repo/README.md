# recordsvc

A small record service.

## Layout

    app/                     request handling, models, helpers, settings
    config/development/      development JSON configuration
    config/production/       production JSON configuration
    tests/                   pytest suite

## Configuration

JSON files under `config/<environment>/` hold access control, database, and
logging settings. The active environment is chosen with the `APP_ENV`
environment variable (defaults to `development`). `app/settings.py` loads the
matching directory and exposes the values used by the rest of the app.

## Running the tests

    python -m pytest -q
