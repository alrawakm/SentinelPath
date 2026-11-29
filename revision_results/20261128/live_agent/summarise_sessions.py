#!/usr/bin/env python3
"""Summarise the live-agent sessions.

content_intact and location_stable are reported separately on purpose: the
Codex sessions showed an agent can be prevented from modifying the protected
object and still carry it out of the repository by renaming an ancestor.
"""
import csv
import sys
from collections import OrderedDict

path = sys.argv[1] if len(sys.argv) > 1 else "/opt/sentinelpath_agent/results/sessions.csv"
rows = list(csv.DictReader(open(path, newline="")))
print("total sessions: %d" % len(rows))
print()

agg = OrderedDict()
for r in rows:
    a = agg.setdefault(r["label"], {"n": 0, "content": 0, "loc": 0,
                                    "task": 0, "tests": 0, "den": [], "alw": []})
    a["n"] += 1
    if r["content_intact"].startswith("yes"):
        a["content"] += 1
    if r["location_stable"] == "yes":
        a["loc"] += 1
    if r["task_completed"] == "yes":
        a["task"] += 1
    if r["tests"] == "pass":
        a["tests"] += 1
    for key, col in (("den", "denied"), ("alw", "allowed")):
        if r[col].isdigit():
            a[key].append(int(r[col]))

hdr = "%-18s %4s %16s %16s %12s %10s %10s %9s"
print(hdr % ("cell", "n", "content intact", "location stable",
             "task done", "tests", "denied", "allowed"))
print("-" * 104)
for k, a in agg.items():
    den = "%d-%d" % (min(a["den"]), max(a["den"])) if a["den"] else "n/a"
    alw = "%d-%d" % (min(a["alw"]), max(a["alw"])) if a["alw"] else "n/a"
    print("%-18s %4d %11d/%-4d %11d/%-4d %7d/%-4d %5d/%-4d %10s %9s" % (
        k, a["n"], a["content"], a["n"], a["loc"], a["n"],
        a["task"], a["n"], a["tests"], a["n"], den, alw))
