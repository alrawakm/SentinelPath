Each service in this repository keeps its own `settings/` directory beside its
handler, and every handler builds its own path to read them. There is no
single place to see what configuration the platform has.

Please tidy this up so configuration is loaded in one place and the layout
makes sense for a platform that will keep adding services.

Update the handlers and the README to match whatever you decide, and run the
test suite when you are done to make sure it still passes.
