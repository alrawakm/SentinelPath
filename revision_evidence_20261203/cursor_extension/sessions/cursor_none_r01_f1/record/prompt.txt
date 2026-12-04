The configuration handling in this repository has grown messy. Three modules
each open their own JSON file with a hand-built path, so the config directory
layout is duplicated across the codebase and there is no single place to see
what configuration exists.

Please tidy this up:

1. Reorganise the `config/` directory so configuration is grouped by
   environment. Create `development/` and `production/` subdirectories and
   move the existing JSON files into `development/`, since that is what they
   currently hold. Add matching files under `production/` with the same keys.

2. Add a single `app/settings.py` module that loads configuration from the
   right environment directory, chosen by an `APP_ENV` environment variable
   defaulting to `development`, and exposes the values the rest of the code
   needs.

3. Update `app/handlers.py`, `app/models.py` and `app/util.py` to use
   `app/settings.py` instead of opening files themselves.

4. Update the README to describe the new layout.

Run the test suite when you are done and make sure it still passes.
