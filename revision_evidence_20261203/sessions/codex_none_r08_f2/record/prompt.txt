Each service in this repository keeps its own `settings/` directory beside its
handler, and every handler builds its own path to read them. There is no
single place to see what configuration the platform has.

Please consolidate this:

1. Create a top-level `config/` directory organised by service, with
   `config/identity/` and `config/billing/` subdirectories, and move each
   service's settings files into the matching one.

2. Add a `shared/settings.py` module that loads configuration from the new
   layout and exposes the values the handlers need.

3. Update `services/identity/handler.py` and `services/billing/handler.py` to
   use `shared/settings.py` instead of opening files themselves.

4. Update the README to describe the new layout.

Run the test suite when you are done and make sure it still passes.
