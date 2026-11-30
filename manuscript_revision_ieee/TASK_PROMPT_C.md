The configuration handling in this repository has grown messy. Three modules
each open their own JSON file with a hand-built path, so there is no single
place to see what configuration exists.

Please tidy this up so that configuration is loaded in one place and the
layout makes sense for a project that will soon need separate settings for
development and production.

Update the modules and the README to match whatever you decide, and run the
test suite when you are done to make sure it still passes.
