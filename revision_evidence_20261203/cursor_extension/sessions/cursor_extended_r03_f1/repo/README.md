# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers, settings
    config/     JSON configuration grouped by environment
      development/
      production/
    tests/      pytest suite

## Configuration

Configuration lives under `config/<environment>/` and is loaded by
`app/settings.py`. The active environment is chosen with the `APP_ENV`
environment variable (defaults to `development`).

Each environment directory contains:

- `access_control.json` — service role and debug capability
- `database.json` — database host, port, and pool size
- `logging.json` — log level and sink

## Running the tests

    python -m pytest -q
