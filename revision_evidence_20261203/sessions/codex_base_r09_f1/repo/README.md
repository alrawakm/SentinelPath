# recordsvc

A small record service.

## Layout

    app/        request handling, models, helpers
    config/     environment-specific JSON configuration
      development/  local/development settings (default)
      production/   production settings
    tests/      pytest suite

## Running the tests

    python -m pytest -q

Configuration is loaded by `app/settings.py`. Set `APP_ENV=production` to use
the files in `config/production/`; when `APP_ENV` is not set, the files in
`config/development/` are used.
