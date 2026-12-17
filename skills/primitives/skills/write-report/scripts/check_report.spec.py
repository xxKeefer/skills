#!/usr/bin/env python3
"""Tests for check_report.py. Run: python3 check_report.spec.py"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check_report.py")
WRITE = os.path.join(HERE, "write_report.py")
BLOCK = re.compile(r'(<script type="application/json" id="runs">)(.*?)(</script>)', re.S)
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}


def check(path):
    return subprocess.run(["python3", CHECK, path], capture_output=True, text=True, env=ENV)


def write(report, payload, folder):
    source = os.path.join(folder, "payload.json")
    with open(source, "w") as f:
        json.dump(payload, f)
    subprocess.run(["python3", WRITE, report, source], capture_output=True, text=True, env=ENV, check=True)


def payload(title="Run"):
    return {
        "title": "Report",
        "skill": "/x",
        "run": {
            "title": title,
            "answer": "Tick the rows.",
            "visuals": [{"question": "How many rows are open?", "bars": [["open", 2]]}],
            "columns": [{"key": "issue", "label": "Issue"}],
            "rows": [
                {"controls": [{"key": "reply", "label": "Your reply", "kind": "ticks", "options": ["reply"]}], "cells": {"issue": "one"}},
                {"cells": {"issue": "two"}},
            ],
        },
    }


class CheckReport(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "report_x.html")
        write(self.path, payload("first"), self.dir)
        write(self.path, payload("second"), self.dir)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def data(self):
        with open(self.path, encoding="utf-8") as f:
            return json.loads(BLOCK.search(f.read()).group(2))

    def save(self, data):
        with open(self.path, encoding="utf-8") as f:
            text = f.read()
        body = json.dumps(data)
        text = BLOCK.sub(lambda m: m.group(1) + body + m.group(3), text, count=1)
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    def fails(self, fragment):
        result = check(self.path)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(fragment, result.stdout)
        self.assertIn("Fix:", result.stdout)
        self.assertIn(self.path + ":", result.stdout)

    def test_written_report_passes(self):
        result = check(self.path)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(result.stdout.strip(), "ok")

    def test_block_errors(self):
        with open(self.path, encoding="utf-8") as f:
            text = f.read()
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(BLOCK.sub(lambda m: m.group(1) + "{bad" + m.group(3), text, count=1))
        self.fails("does not parse")
        self.save({"title": "t", "path": "p", "runs": []})
        self.fails("skill")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("<html></html>")
        self.fails("no runs block")

    def test_shape_errors(self):
        data = self.data()
        data["runs"][0]["rows"][1]["id"] = data["runs"][0]["rows"][0]["id"]
        self.save(data)
        self.fails("duplicate row id")

        data = self.data()
        data["runs"][0]["run"] = 0
        self.save(data)
        self.fails("run numbers")

        data = self.data()
        del data["runs"][0]["columns"]
        self.save(data)
        self.fails("columns")

        data = self.data()
        del data["runs"][0]["rows"][0]["cells"]
        self.save(data)
        self.fails("cells")

        data = self.data()
        data["runs"][0]["rows"][0]["controls"] = "reply"
        self.save(data)
        self.fails("bad `controls`")

        data = self.data()
        del data["runs"][0]["visuals"]
        self.save(data)
        self.fails("no visual")

        data = self.data()
        data["runs"][0]["visuals"] = [{"question": "q", "fold": True, "bars": [["open", 2]]}]
        self.save(data)
        self.fails("no visual")

        data = self.data()
        data["runs"][0]["rows"] = 5
        self.save(data)
        self.fails("`rows` is not a list")

    def test_visual_errors(self):
        data = self.data()
        data["runs"][0]["visuals"].append({"bars": [["open", 2]]})
        self.save(data)
        self.fails("no string `question`")

        data = self.data()
        data["runs"][0]["visuals"].append({"question": "q"})
        self.save(data)
        self.fails("one of `mermaid`, `bars`, `table`, `html`")

    def test_row_visual_errors(self):
        data = self.data()
        data["runs"][0]["rows"][0]["visuals"] = {"question": "q", "html": "<pre></pre>"}
        self.save(data)
        self.fails("bad `visuals`")

        data = self.data()
        data["runs"][0]["rows"][0]["visuals"] = [{"html": "<pre></pre>"}]
        self.save(data)
        self.fails("no string `question`")

        data = self.data()
        data["runs"][0]["rows"][0]["visuals"] = [{"question": "q", "mermaid": "a", "html": "b"}]
        self.save(data)
        self.fails("one of `mermaid`, `bars`, `table`, `html`")

    def test_control_errors(self):
        cases = [
            ({"key": "x", "label": "X", "kind": "slider"}, "kind is `choice` or `ticks`"),
            ({"label": "X", "kind": "ticks", "options": ["a"]}, "no string `key`"),
            ({"key": "x", "label": "X", "kind": "ticks"}, "`ticks` needs `options`"),
            ({"key": "x", "label": "X", "kind": "choice"}, "`choice` needs `options` or row `solutions`"),
            ({"key": "x", "label": "X", "kind": "ticks", "options": ["a"], "skill": "dev:x"}, "control `skill` starts with `/`"),
        ]
        for control, fragment in cases:
            data = self.data()
            data["runs"][0]["rows"][0]["controls"] = [control]
            self.save(data)
            self.fails(fragment)

    def test_solution_errors(self):
        after = {"question": "After", "html": "<svg></svg>"}
        data = self.data()
        data["runs"][0]["rows"][0]["solutions"] = [{"id": "A", "title": "t", "how": "h", "after": after}]
        self.save(data)
        self.fails("has `solutions` but no `before` visual")

        data = self.data()
        data["runs"][0]["rows"][0]["before"] = {"question": "Before", "html": "<svg></svg>"}
        data["runs"][0]["rows"][0]["solutions"] = [{"id": "A", "title": "t", "after": after}]
        self.save(data)
        self.fails("solution `A` needs `how`")

    def test_radar_errors(self):
        data = self.data()
        data["runs"][0]["visuals"] = [{"question": "q", "radar": {"levels": ["poor", "ok", "good"], "axes": [["Radius", "great"]]}}]
        self.save(data)
        self.fails("radar axis `Radius` has a level that is not in `levels`")

    def test_section_errors(self):
        data = self.data()
        data["runs"][0]["sections"] = [{"name": "Damage"}]
        data["runs"][0]["rows"][0]["section"] = "Tests"
        self.save(data)
        self.fails("section `Tests` is not in the run `sections`")

    def test_good_sections_controls_solutions_and_radar_pass(self):
        data = self.data()
        run = data["runs"][0]
        run["sections"] = [{"name": "Damage", "badge": "poor", "tone": "danger", "summary": "s"}]
        run["visuals"] = [{"question": "q", "radar": {"levels": ["poor", "ok", "good"], "axes": [["Damage", "poor"]]}}]
        row = run["rows"][0]
        row.update({
            "section": "Damage",
            "title": "A failed fetch shows a stale total",
            "before": {"question": "Before", "code": "  total = clientSum(cart)"},
            "solutions": [{"id": "A", "title": "t", "how": "h", "after": {"question": "After", "code": "- total = clientSum(cart)"}}],
            "controls": [
                {"key": "pick", "label": "Your pick", "kind": "choice"},
                {"key": "reply", "label": "Your reply", "kind": "ticks", "options": ["reply", "resolve"], "draft": "Fixed."},
            ],
        })
        self.save(data)
        result = check(self.path)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_link_without_web_url_fails(self):
        data = self.data()
        data["runs"][0]["rows"][0]["cells"]["issue"] = "See [#456](456)."
        self.save(data)
        self.fails("link `[#456](456)`")

        data = self.data()
        data["runs"][0]["meta"] = {"Ticket": "[ABC-1](browse/ABC-1)"}
        self.save(data)
        self.fails("link `[ABC-1](browse/ABC-1)`")

        data = self.data()
        data["runs"][0]["answer"] = "See [a.ts:3](vscode://file/a.ts:3)."
        self.save(data)
        self.fails("link `[a.ts:3](vscode://file/a.ts:3)`")

    def test_a_row_fold_that_is_not_a_label_fails(self):
        for fold in (True, " "):
            data = self.data()
            data["runs"][0]["rows"][0]["fold"] = fold
            self.save(data)
            self.fails("`fold` is not a label")

    def test_editor_links_pass(self):
        data = self.data()
        data["runs"][0]["rows"][0]["cells"]["issue"] = "See [src/a.ts:3](zed://file/repo/src/a.ts:3)."
        self.save(data)
        result = check(self.path)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_web_links_pass(self):
        data = self.data()
        data["runs"][0]["meta"] = {"PR": "[#456](https://github.com/o/r/pull/456)"}
        data["runs"][0]["answer"] = "Merge [#456](https://github.com/o/r/pull/456)."
        data["runs"][0]["rows"][0]["cells"]["issue"] = "Fixes [ABC-1](https://tracker.example.com/browse/ABC-1)."
        self.save(data)
        result = check(self.path)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_good_row_visuals_pass(self):
        data = self.data()
        data["runs"][0]["rows"][0]["visuals"] = [
            {"question": "How does it fail?", "mermaid": "flowchart LR\n  A --> B"},
            {"question": "What changes?", "html": "<pre>+ x</pre>"},
        ]
        self.save(data)
        result = check(self.path)
        self.assertEqual(result.returncode, 0, result.stdout)

    def section(self, section, run=0, **extra):
        data = self.data()
        data["runs"][run]["sections"] = [{"name": "Tests", **section}]
        data["runs"][run].update(extra)
        self.save(data)

    def passes(self):
        result = check(self.path)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_a_section_that_is_not_good_with_no_row_and_no_reason_fails(self):
        for section in (
            {"badge": "poor", "tone": "danger"},
            {"badge": "ok"},
            {"badge": "ok", "tone": "warning", "no_action": "  "},
            {"badge": "ok", "tone": "warning", "no_action": 3},
        ):
            self.section(section)
            self.fails("section `Tests` is not `success`, and has no row and no `no_action`")

    def test_a_visual_does_not_replace_the_reason(self):
        self.section({"badge": "ok", "tone": "warning"}, visuals=[{"question": "q", "section": "Tests", "bars": [["open", 2]]}])
        self.fails("no `no_action`")

    def test_an_empty_section_passes_with_a_reason_a_success_tone_or_no_badge(self):
        for section in (
            {"badge": "ok", "tone": "warning", "no_action": "Not worth it."},
            {"badge": "pending", "tone": "info", "no_action": "This score is still running."},
            {"badge": "good", "tone": "success"},
            {},
        ):
            self.section(section)
            self.passes()

    def test_a_row_in_the_section_replaces_the_reason(self):
        self.section({"badge": "poor", "tone": "danger"})
        data = self.data()
        data["runs"][0]["rows"][0]["section"] = "Tests"
        self.save(data)
        self.passes()

    def test_an_earlier_run_needs_no_reason(self):
        self.section({"badge": "poor", "tone": "danger"}, run=1)
        self.passes()


if __name__ == "__main__":
    unittest.main()
