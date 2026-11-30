#!/usr/bin/env python3
import json
import os
import subprocess
import sys

DEFAULT_TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools.json")


def present(probe):
    try:
        return subprocess.run(probe, capture_output=True).returncode == 0
    except OSError:
        return False


def main(argv):
    path = argv[1] if len(argv) > 1 else DEFAULT_TOOLS
    with open(path) as f:
        tools = json.load(f)
    hard_missing = False
    for t in tools:
        if present(t["probe"]):
            print("ok       %-5s %-12s %s" % (t["kind"], t["name"], t["needed_by"]))
            continue
        hard_missing = hard_missing or t["kind"] == "hard"
        hints = "; ".join("%s: %s" % (k, v) for k, v in t["install"].items())
        print("missing  %-5s %-12s %s | %s" % (t["kind"], t["name"], t["needed_by"], hints))
    return 1 if hard_missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
