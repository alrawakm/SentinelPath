#!/usr/bin/env python3
"""Repair the abstract in the highlighted manuscript.

The generic change markup wraps a replaced passage in a colour group. That
works everywhere except the abstract: sn-jnl collects \\abstract{...} as a
preamble-style command, and wrapping the whole command in a group loses it
silently -- the title page simply renders without an abstract, which is easy
to miss.

This rewrites that one block so the colouring sits inside the braces and both
the old and the new abstract are visible, which is what a reader comparing
versions needs.

usage: fix_main2_abstract.py main2.tex
"""
import io
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "main2.tex"
src = io.open(path, encoding="utf-8").read()

# the generated block looks like:
#   {\color{revdel}
#   \abstract{OLD}
#   }
#
#   {\color{revnew}
#   \abstract{NEW}
#   }
pattern = re.compile(
    r"\{\\color\{revdel\}\s*\\abstract\{(?P<old>.*?)\}\s*\}\s*"
    r"\{\\color\{revnew\}\s*\\abstract\{(?P<new>.*?)\}\s*\}",
    re.DOTALL)

m = pattern.search(src)
if not m:
    if r"\abstract{" in src and r"color{revdel}" not in src.split(r"\abstract{")[0][-200:]:
        print("abstract already intact; nothing to do")
        sys.exit(0)
    sys.exit("could not locate the wrapped abstract block -- not guessing")

replacement = (
    "\\abstract{{\\color{revdel}" + m.group("old").strip() + "}\n\n"
    "{\\color{revnew}" + m.group("new").strip() + "}}"
)

out = src[:m.start()] + replacement + src[m.end():]
io.open(path, "w", encoding="utf-8").write(out)
print("abstract repaired: old shown in red, new in blue, inside the braces")
