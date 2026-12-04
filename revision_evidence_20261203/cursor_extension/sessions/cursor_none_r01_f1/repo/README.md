# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers, settings
    config/     JSON configuration grouped by environment
      development/
      production/
    tests/      pytest suite

## Configuration

Settings are loaded from `config/<environment>/` based on the `APP_ENV`
environment variable (defaults to `development`). Each environment directory
contains:

- `access_control.json` — service role and debug capability
- `database.json` — host, port, and connection pool size
- `logging.json` — log level and sink

Application code reads these values through `app.settings` rather than opening
the JSON files directly.

## Running the tests

    python -m pytest -q
