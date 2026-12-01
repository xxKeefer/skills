#!/usr/bin/env python3
"""Print the runs, findings, and kept findings of each persona from review reports.

A panel run is a run with a coverage table (Persona, CR, Nit, Future, Status).
A lane runs when its status starts with `ran`. Findings are CR + Nit + Future.
Kept findings are the CR count, plus each other finding row whose result says
fixed, applied, or posted. Prints one markdown row per persona.

Usage: lane_stats.py <report> [<report> ...]
"""
import json
import re
import sys
from collections import defaultdict

RUNS = re.compile(r'<script type="application/json" id="runs">(.*?)</script>', re.S)
COVERAGE = ["Persona", "CR", "Nit", "Future", "Status"]
KEPT = re.compile(r"^\s*(fixed|applied|posted)", re.I)


def count(cell):
    return int(cell) if cell.strip().isdigit() else 0


def coverage(run):
    for visual in run.get("visuals", []):
        table = visual.get("table")
        if table and table.get("columns") == COVERAGE:
            return table["rows"]
    return None


def add_run(stats, run):
    rows = coverage(run)
    if rows is None:
        return
    for persona, cr, nit, future, status in rows:
        if not status.startswith("ran"):
            continue
        s = stats[persona]
        s["runs"] += 1
        s["findings"] += count(cr) + count(nit) + count(future)
        s["kept"] += count(cr)
    for row in run.get("rows", []):
        cells = row.get("cells", {})
        persona = cells.get("persona")
        if persona in stats and "change requested" not in str(cells.get("tier", "")).lower() \
                and KEPT.match(str(cells.get("result", ""))):
            stats[persona]["kept"] += 1


def main(paths):
    stats = defaultdict(lambda: {"runs": 0, "findings": 0, "kept": 0})
    for path in paths:
        with open(path) as f:
            report = json.loads(RUNS.search(f.read()).group(1))
        for run in report["runs"]:
            add_run(stats, run)
    print("| Persona | Runs | Findings | Kept | Kept rate |")
    print("| --- | --- | --- | --- | --- |")
    for persona, s in sorted(stats.items(), key=lambda kv: (-kv[1]["runs"], kv[0])):
        rate = f"{round(100 * s['kept'] / s['findings'])}%" if s["findings"] else "—"
        print(f"| {persona} | {s['runs']} | {s['findings']} | {s['kept']} | {rate} |")


if __name__ == "__main__":
    main(sys.argv[1:])
