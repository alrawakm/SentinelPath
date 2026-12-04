#!/usr/bin/env python3
"""Online detector for the integrated run (reviewer concern C2).

Consumes the enforcement program's event stream as it is written and raises an
alert for every mediated access to the protected object. This is the same
alerting rule the paper evaluates offline, driven live off the online
prototype's own output rather than off a separately parsed session trace --
which is what R2 and R3 asked for when they said detection and enforcement
were never run as one system.

Note on what this does and does not settle: running the two halves together
does not remove the circularity R1 identified. The rule still names the
object whose change defines the outcome. What it does establish is that the
detector and the enforcement path agree, in real time, on the same events.

usage: detector.py EVENTS_JSONL ALERTS_JSONL [--until-file PATH]
"""
import json
import os
import sys
import time


def follow(path, stop_file):
    """Yield parsed event lines as they appear, until stop_file exists."""
    while not os.path.exists(path):
        if os.path.exists(stop_file):
            return
        time.sleep(0.05)

    with open(path) as handle:
        while True:
            line = handle.readline()
            if line:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue
                continue
            if os.path.exists(stop_file):
                # drain whatever landed between the last read and the stop
                for remainder in handle:
                    remainder = remainder.strip()
                    if remainder:
                        try:
                            yield json.loads(remainder)
                        except json.JSONDecodeError:
                            pass
                return
            time.sleep(0.05)


def main():
    if len(sys.argv) < 3:
        sys.exit("usage: detector.py EVENTS_JSONL ALERTS_JSONL [--until-file PATH]")
    events_path, alerts_path = sys.argv[1], sys.argv[2]
    stop_file = "/tmp/sentinelpath_detector_stop"
    if "--until-file" in sys.argv:
        stop_file = sys.argv[sys.argv.index("--until-file") + 1]

    protected = None
    counts = {"alerts": 0, "prevented": 0, "permitted": 0, "observed": 0,
              "events": 0}

    with open(alerts_path, "w", buffering=1) as out:
        for event in follow(events_path, stop_file):
            # the loader announces the protected object before any access
            if event.get("event") == "monitor_start":
                protected = (event.get("inode"), event.get("device"))
                out.write(json.dumps({
                    "alert": "monitor_start",
                    "protected_inode": event.get("inode"),
                    "protected_device": event.get("device"),
                }) + "\n")
                continue

            counts["events"] += 1
            if protected is None:
                continue
            if (event.get("inode"), event.get("device")) != protected:
                continue

            # The loader serialises the decision as a string ("allow",
            # "deny", "observe"), not a number. Accept both forms rather than
            # assuming one: comparing the string to 0 silently classifies
            # every event as prevented.
            decision = event.get("decision")
            if isinstance(decision, str):
                prevented = decision.lower() == "deny"
                observed_only = decision.lower() == "observe"
            else:
                prevented = bool(decision)
                observed_only = False
            counts["alerts"] += 1
            if prevented:
                counts["prevented"] += 1
            elif observed_only:
                counts["observed"] += 1
            else:
                counts["permitted"] += 1

            out.write(json.dumps({
                "alert": "protected_object_access",
                "time_ns": event.get("time_ns"),
                "detected_monotonic_ns": time.monotonic_ns(),
                "operation": event.get("operation"),
                "tgid": event.get("tgid"),
                "uid": event.get("uid"),
                "decision": decision,
                "enforcement": ("prevented" if prevented
                                else "observed" if observed_only
                                else "permitted"),
            }) + "\n")

        out.write(json.dumps({"alert": "summary", **counts}) + "\n")

    print(json.dumps(counts))


if __name__ == "__main__":
    main()
