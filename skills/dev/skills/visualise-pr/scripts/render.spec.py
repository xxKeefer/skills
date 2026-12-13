#!/usr/bin/env python3
"""Tests for render.py and the page logic. Run: python3 render.spec.py"""
import copy
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "render.py"
TEMPLATE = HERE.parent / "template.html"
AXES = ["Radius", "Complexity", "Damage", "Depth", "Coupling", "Tests", "Performance"]


def walkthrough():
    axes = [{"name": n, "score": "good", "summary": f"{n} is fine.", "problems": []} for n in AXES]
    axes[1] = {
        "name": "Complexity",
        "score": "poor",
        "summary": "One function does two jobs.",
        "problems": [
            {
                "title": "parse() reads and validates",
                "what": "parse() is 140 lines with nesting 6.",
                "why": "A reader holds both jobs in mind to change either.",
                "where": "src/parse.ts:12",
                "before": {"mermaid": "flowchart LR\n  A[parse] --> B[read]\n  A --> C[validate]"},
                "solutions": [
                    {"title": "Split in two", "how": "Extract validate().", "after": {"code": "- parse()\n+ read()\n+ validate()"}},
                    {"title": "Table of rules", "how": "Move the checks to a rule table.", "after": {"html": "<svg></svg>"}},
                ],
            }
        ],
    }
    return {"title": "PR #7: parser", "target": "https://example.com/pr/7", "head": "abc1234", "lede": "Two axes need work.", "axes": axes}


class Render(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.out = os.path.join(self.dir, "walkthrough_pr-7.html")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def run_tool(self, data):
        src = os.path.join(self.dir, "in.json")
        Path(src).write_text(json.dumps(data))
        return subprocess.run(["python3", "-I", str(SCRIPT), self.out, src], capture_output=True, text=True)

    def block(self):
        text = Path(self.out).read_text()
        raw = re.search(r'<script type="application/json" id="walkthrough">(.*?)</script>', text, re.S).group(1)
        return json.loads(raw.replace("<\\/", "</"))

    def test_writes_the_page_and_prints_its_url(self):
        r = self.run_tool(walkthrough())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "file://" + os.path.abspath(self.out))
        self.assertEqual(self.block()["title"], "PR #7: parser")

    def test_gives_each_problem_an_axis_id_and_each_solution_a_letter(self):
        self.run_tool(walkthrough())
        problem = self.block()["axes"][1]["problems"][0]
        self.assertEqual(problem["id"], "complexity.1")
        self.assertEqual([s["id"] for s in problem["solutions"]], ["A", "B"])

    def test_sets_the_report_path_for_the_prompt(self):
        self.run_tool(walkthrough())
        self.assertEqual(self.block()["path"], os.path.abspath(self.out))

    def test_escapes_a_closing_script_tag_in_the_data(self):
        data = walkthrough()
        data["lede"] = "</script><b>x</b>"
        self.run_tool(data)
        text = Path(self.out).read_text()
        self.assertNotIn("</script><b>", text)
        self.assertEqual(self.block()["lede"], "</script><b>x</b>")

    def test_needs_the_seven_refine_axes_in_order(self):
        data = walkthrough()
        data["axes"] = data["axes"][::-1]
        r = self.run_tool(data)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Radius, Complexity, Damage, Depth, Coupling, Tests, Performance", r.stderr)
        self.assertFalse(os.path.exists(self.out))

    def test_a_score_is_poor_ok_or_good(self):
        data = walkthrough()
        data["axes"][0]["score"] = "great"
        r = self.run_tool(data)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Radius: score", r.stderr)

    def test_a_problem_needs_each_part(self):
        for key in ("title", "what", "why", "before", "solutions"):
            data = walkthrough()
            del data["axes"][1]["problems"][0][key]
            r = self.run_tool(data)
            self.assertEqual(r.returncode, 1, key)
            self.assertIn(f"complexity.1: needs {key}", r.stderr)

    def test_a_solution_needs_a_title_a_how_and_an_after_visual(self):
        for key in ("title", "how", "after"):
            data = walkthrough()
            del data["axes"][1]["problems"][0]["solutions"][1][key]
            r = self.run_tool(data)
            self.assertEqual(r.returncode, 1, key)
            self.assertIn(f"complexity.1 B: needs {key}", r.stderr)

    def test_a_visual_is_one_of_code_mermaid_or_html(self):
        data = walkthrough()
        data["axes"][1]["problems"][0]["before"] = {"chart": "x"}
        r = self.run_tool(data)
        self.assertEqual(r.returncode, 1)
        self.assertIn("complexity.1 before: give one of code, mermaid, html", r.stderr)

    def test_reports_every_error_at_once(self):
        data = walkthrough()
        data["axes"][0]["score"] = "great"
        del data["axes"][1]["problems"][0]["why"]
        r = self.run_tool(data)
        self.assertEqual(len(r.stderr.strip().splitlines()), 2, r.stderr)


def logic(expr):
    text = TEMPLATE.read_text()
    code = re.search(r'<script id="logic">(.*?)</script>', text, re.S).group(1)
    js = "const window = {};\n" + code + f"\nconsole.log(JSON.stringify({expr}));"
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


class Logic(unittest.TestCase):
    def test_score_radius_puts_good_outside_and_poor_one_notch_from_the_centre(self):
        radii = logic('["poor", "ok", "good"].map((s) => window.Walk.radius(s, 100))')
        self.assertEqual(radii, [25, 50, 75])

    def test_arms_start_at_the_top_and_go_clockwise(self):
        points = logic("[0, 1].map((i) => window.Walk.point(i, 7, 10).map((n) => Math.round(n * 100) / 100))")
        self.assertEqual(points[0], [0, -10])
        self.assertGreater(points[1][0], 0)

    def test_the_prompt_lists_each_pick_with_its_solution_and_note(self):
        data = walkthrough()
        data["path"] = "/abs/walkthrough_pr-7.html"
        data["axes"][1]["problems"][0]["id"] = "complexity.1"
        for s, letter in zip(data["axes"][1]["problems"][0]["solutions"], "AB"):
            s["id"] = letter
        picks = {"complexity.1": {"solution": "B", "note": "Keep the old name."}}
        text = logic(f"window.Walk.prompt({json.dumps(data)}, {json.dumps(picks)})")
        self.assertEqual(
            text,
            "/dev:refine https://example.com/pr/7\n"
            "Apply these picks from @/abs/walkthrough_pr-7.html as extra actions:\n"
            "- complexity.1 parse() reads and validates: B. Table of rules. Move the checks to a rule table.\n"
            "  Note: Keep the old name.",
        )

    def test_a_skipped_problem_is_left_out_and_no_pick_gives_a_hint(self):
        data = walkthrough()
        text = logic(f'window.Walk.prompt({json.dumps(data)}, {{"complexity.1": {{"solution": "skip", "note": "x"}}}})')
        self.assertEqual(text, "Pick a solution to build the prompt.")


if __name__ == "__main__":
    unittest.main()
