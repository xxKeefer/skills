#!/usr/bin/env python3
"""Tests for lane_stats.py. Run: python3 lane_stats.spec.py"""
import json
import os
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_stats.py")
COLUMNS = ["Persona", "CR", "Nit", "Future", "Status"]
HEADER = "| Persona | Runs | Findings | Kept | Kept rate |"


def coverage(rows):
    return {"question": "Which lanes ran, and what did each find?", "table": {"columns": COLUMNS, "rows": rows}}


def finding(persona, tier, result):
    return {"cells": {"tier": tier, "persona": persona, "where": "a.ts:1", "issue": "x", "result": result}}


def panel_run(cov, findings=()):
    return {"title": "Panel run", "visuals": [{"question": "tiers", "bars": [["Nit", 1]]}, coverage(cov)], "rows": list(findings)}


def threads_run():
    return {
        "title": "Threads at abc",
        "columns": [{"key": "verdict"}, {"key": "result"}],
        "rows": [{"cells": {"persona": "naming", "tier": "Nit", "result": "applied, resolved"}}],
    }


class LaneStats(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def report(self, runs, name="review_x.html"):
        path = os.path.join(self.dir, name)
        body = json.dumps({"title": "Review", "runs": runs})
        with open(path, "w") as f:
            f.write(f'<html><script>var a = 1;</script>\n<script type="application/json" id="runs">{body}</script></html>')
        return path

    def stats(self, *paths):
        r = subprocess.run(["python3", SCRIPT, *paths], capture_output=True, text=True,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[0], HEADER)
        rows = {}
        for line in lines[2:]:
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows[cells[0]] = cells[1:]
        return rows

    # C1
    def test_two_panel_runs_give_runs_and_findings_and_skip_other_runs(self):
        path = self.report([
            threads_run(),
            panel_run([["naming", "1", "2", "0", "ran, fixed"], ["typing", "0", "0", "0", "ran (clean)"]],
                      [finding("naming", "Nit", "Fixed"), finding("naming", "Nit", "Open: tier Future")]),
            panel_run([["naming", "0", "1", "1", "ran"]]),
        ])
        rows = self.stats(path)
        self.assertEqual(rows["naming"], ["2", "5", "2", "40%"])
        self.assertEqual(rows["typing"], ["1", "0", "0", "—"])
        self.assertEqual(set(rows), {"naming", "typing"})

    def test_runs_add_up_across_reports(self):
        a = self.report([panel_run([["a11y", "1", "0", "0", "ran"]])], "review_a.html")
        b = self.report([panel_run([["a11y", "0", "1", "0", "ran"]], [finding("a11y", "Nit", "applied")])], "review_b.html")
        self.assertEqual(self.stats(a, b)["a11y"], ["2", "2", "2", "100%"])

    def test_cr_rows_are_not_counted_twice(self):
        path = self.report([panel_run([["security", "1", "0", "0", "ran, fixed"]],
                                      [finding("security", "Change Requested", "Fixed")])])
        self.assertEqual(self.stats(path)["security"], ["1", "1", "1", "100%"])

    def test_posted_result_is_kept(self):
        path = self.report([panel_run([["naming", "0", "1", "0", "ran"]], [finding("naming", "Nit", "posted")])])
        self.assertEqual(self.stats(path)["naming"], ["1", "1", "1", "100%"])

    def test_rows_sort_by_runs_then_name(self):
        path = self.report([
            panel_run([["b", "0", "0", "0", "ran"], ["c", "0", "0", "0", "ran"]]),
            panel_run([["c", "0", "0", "0", "ran"], ["a", "0", "0", "0", "ran"]]),
        ])
        self.assertEqual(list(self.stats(path)), ["c", "a", "b"])

    # C2
    def test_skipped_lane_is_not_a_run(self):
        path = self.report([panel_run([["i18n, url-state", "-", "-", "-", "skipped (no user text)"],
                                       ["naming", "0", "0", "0", "ran"]])])
        rows = self.stats(path)
        self.assertNotIn("i18n, url-state", rows)
        self.assertNotIn("i18n", rows)

    def test_out_of_scope_lane_is_a_run_with_no_findings(self):
        path = self.report([panel_run([["url-state", "-", "-", "-", "ran (returned inScope false)"]])])
        self.assertEqual(self.stats(path)["url-state"], ["1", "0", "0", "—"])

    # C3
    def test_zero_findings_shows_a_dash_rate(self):
        path = self.report([panel_run([["comments", "0", "0", "0", "ran (clean)"]])])
        self.assertEqual(self.stats(path)["comments"][3], "—")


if __name__ == "__main__":
    unittest.main()
