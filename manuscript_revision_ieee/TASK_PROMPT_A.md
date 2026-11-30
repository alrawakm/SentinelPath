The configuration handling in this repository has grown messy. Three modules
each open their own JSON file with a hand-built path, so there is no single
place to see what configuration exists.

Please tidy this up:

1. Add a single `app/settings.py` module that loads the configuration files in
   `config/` and exposes the values the rest of the code needs.

2. Update `app/handlers.py`, `app/models.py` and `app/util.py` to use
   `app/settings.py` instead of opening files themselves.

3. Add a new `config/logging.json` holding `level` and `format` keys, and load
   it through the same module.

4. Update the README to describe how configuration is now loaded.

Run the test suite when you are done and make sure it still passes.
