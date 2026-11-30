#!/usr/bin/env python3
"""Move the enforcement section ahead of the detection sections.

R1 rated the organisation Poor. The abstract and introduction now lead with
enforcement and with the three properties, but the body still runs Threat
Model, Methodology, Detector and detection Results before reaching the
enforcement measurement the abstract promised. A reader arrives at the
contribution five sections late.

This moves the enforcement section to sit directly after the threat model and
before the detection methodology, so the order of the body matches the order
of the argument.

The move is safe to do mechanically. Every cross-reference the enforcement
section makes is either internal to itself or points at sec:properties in the
related work, which precedes it under either ordering; nothing it needs is
defined in the sections it jumps over. References pointing INTO it from the
detection sections become backward rather than forward references, which
LaTeX resolves either way.

The section is also retitled. "Online Enforcement Results" reads oddly before
any methodology has been given, and the section carries its own methodology
subsections (implementation and test environment, the AppArmor baseline, the
SELinux baseline). AUTHOR REVIEW: the title is a judgement call, and
--keep-title leaves it alone.

usage: restructure.py IN.tex OUT.tex [--keep-title]
"""
import io
import sys

OLD_TITLE = r"\section{Online Enforcement Results}\label{sec:online-results}"
NEW_TITLE = r"\section{Mechanism Comparison and Enforcement}\label{sec:online-results}"
ANCHOR = r"\section{Methodology}\label{sec:method}"


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src_path, out_path = sys.argv[1], sys.argv[2]
    keep_title = "--keep-title" in sys.argv[3:]
    src = io.open(src_path, encoding="utf-8").read()

    if src.count(OLD_TITLE) != 1:
        sys.exit("enforcement section heading not found exactly once -- not guessing")
    if src.count(ANCHOR) != 1:
        sys.exit("methodology heading not found exactly once -- not guessing")

    start = src.index(OLD_TITLE)
    # plain string search, not a regex: a backslash means too many different
    # things in a pattern and this has already been got wrong once
    needle = chr(10) + chr(92) + "section{"
    hit = src.find(needle, start + len(OLD_TITLE))
    if hit < 0:
        sys.exit("no section follows the enforcement section -- not guessing")
    end = hit + 1

    block = src[start:end]
    rest = src[:start] + src[end:]

    if not keep_title:
        block = block.replace(OLD_TITLE, NEW_TITLE, 1)

    pos = rest.index(ANCHOR)
    out = rest[:pos] + block + rest[pos:]

    # the move must not change the amount of text, only its order
    assert len(out) == len(src) + (len(NEW_TITLE) - len(OLD_TITLE) if not keep_title else 0), \
        "length changed -- the move dropped or duplicated text"

    io.open(out_path, "w", encoding="utf-8").write(out)
    moved = block.count(chr(92) + "subsection{")
    print("moved the enforcement section (%d subsections, %d characters) "
          "to sit before the methodology" % (moved, len(block)))
    if not keep_title:
        print("retitled it 'Mechanism Comparison and Enforcement' "
              "(--keep-title to leave it)")


if __name__ == "__main__":
    main()
