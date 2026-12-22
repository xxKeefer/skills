#!/usr/bin/env python3
"""Tests for the pure page logic in template.html. Run: python3 template_logic.spec.py"""
import json
import re
import subprocess
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template.html"


def logic(expr):
    code = re.search(r'<script id="logic">(.*?)</script>', TEMPLATE.read_text(), re.S).group(1)
    js = "const window = {};\n" + code + f"\nconsole.log(JSON.stringify({expr}));"
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


def report():
    pick = {"key": "pick", "label": "Your pick", "kind": "choice"}
    reply = {"key": "reply", "label": "Your reply", "kind": "ticks", "options": ["reply", "resolve"]}
    return {
        "skill": "/dev:resolve-feedback",
        "path": "/abs/walkthrough_pr-7.html",
        "runs": [
            {"run": 2, "rows": [
                {"id": "r2.1", "section": "Damage", "solutions": [{"id": "A", "title": "Fail loudly", "how": "Show an error."}], "controls": [pick, reply]},
                {"id": "r2.2", "section": "Tests", "controls": [reply]},
            ]},
            {"run": 1, "rows": [{"id": "r1.1", "controls": [reply]}]},
        ],
    }


class Logic(unittest.TestCase):
    def test_radius_puts_the_top_level_outside_and_the_lowest_one_notch_from_the_centre(self):
        self.assertEqual(logic('["poor", "ok", "good"].map((l) => window.Report.radius(l, ["poor", "ok", "good"], 100))'), [25, 50, 75])

    def test_arms_start_at_the_top_and_go_clockwise(self):
        points = logic("[0, 1].map((i) => window.Report.point(i, 7, 10).map((n) => Math.round(n * 100) / 100))")
        self.assertEqual(points[0], [0, -10])
        self.assertGreater(points[1][0], 0)

    def test_sections_keep_the_run_order_then_first_use(self):
        run = {"sections": [{"name": "Tests"}], "rows": [{"section": "Damage"}, {"section": "Tests"}, {}]}
        names = logic(f"window.Report.sections({json.dumps(run)}).map((s) => [s.name, s.rows.length])")
        self.assertEqual(names, [["Tests", 1], ["Damage", 1], ["Findings", 1]])

    def test_the_prompt_has_one_line_for_each_control_and_its_own_note_under_it(self):
        state = {
            "r2.1": {"pick": {"value": ["A"], "note": "Keep the old name."}, "reply": {"value": ["reply", "resolve"], "note": "Fixed in abc."}},
            "r2.2": {"reply": {"value": [], "note": "ignored"}},
        }
        text = logic(f"window.Report.prompt({json.dumps(report())}, {json.dumps(state)})")
        self.assertEqual(
            text,
            "/dev:resolve-feedback @/abs/walkthrough_pr-7.html\n"
            "- r2.1 pick: A. Fail loudly. Show an error.\n"
            "  Note: Keep the old name.\n"
            "- r2.1 reply: reply+resolve\n"
            "  Note: Fixed in abc.",
        )

    def test_a_control_with_its_own_skill_gets_its_own_block_in_control_order(self):
        data = report()
        data["runs"][0]["rows"][0]["controls"][1] = {**data["runs"][0]["rows"][0]["controls"][1], "skill": "/dev:provide-feedback"}
        state = {"r2.1": {"pick": {"value": ["A"], "note": ""}, "reply": {"value": ["reply"], "note": "Done."}}}
        text = logic(f"window.Report.prompt({json.dumps(data)}, {json.dumps(state)})")
        self.assertEqual(
            text,
            "/dev:resolve-feedback @/abs/walkthrough_pr-7.html\n"
            "- r2.1 pick: A. Fail loudly. Show an error.\n"
            "\n"
            "/dev:provide-feedback @/abs/walkthrough_pr-7.html\n"
            "- r2.1 reply: reply\n"
            "  Note: Done.",
        )

    def test_the_sharpen_prompt_names_the_report_and_the_row(self):
        self.assertEqual(logic(f"window.Report.sharpen({json.dumps(report())}, {{id: 'r1.1'}})"), "/dev:sharpen @/abs/walkthrough_pr-7.html r1.1")

    def test_skip_and_empty_ticks_give_a_hint(self):
        state = {"r2.1": {"pick": {"value": ["skip"], "note": "x"}}}
        self.assertEqual(logic(f"window.Report.prompt({json.dumps(report())}, {json.dumps(state)})"), "Pick or tick a row to build the prompt.")

    def test_a_note_with_line_breaks_cannot_be_read_as_a_new_prompt_line(self):
        state = {"r2.1": {"reply": {"value": ["reply"], "note": "One.\r\n- r2.2 reply: resolve\n\n  code\n"}}}
        text = logic(f"window.Report.prompt({json.dumps(report())}, {json.dumps(state)})")
        self.assertEqual(
            text,
            "/dev:resolve-feedback @/abs/walkthrough_pr-7.html\n"
            "- r2.1 reply: reply\n"
            "  Note: One.\n"
            "    - r2.2 reply: resolve\n"
            "    \n"
            "      code",
        )

    def empty(self, section, rows=(), visuals=()):
        run = {"sections": [{"name": "Tests", **section}], "rows": [{"section": "Tests"} for _ in rows], "visuals": [{"section": "Tests"} for _ in visuals]}
        return logic(f"window.Report.emptyLine(window.Report.sections({json.dumps(run)})[0])")

    def test_an_empty_section_shows_its_reason_in_a_neutral_tone(self):
        section = {"badge": "ok", "tone": "warning", "no_action": "Not worth it."}
        self.assertEqual(self.empty(section), {"text": "Not worth it.", "good": False})
        self.assertEqual(self.empty(section, visuals=[1]), {"text": "Not worth it.", "good": False})
        self.assertIsNone(self.empty(section, rows=[1]))

    def test_the_green_line_shows_only_for_a_success_tone_or_no_badge(self):
        green = {"text": "Nothing to act on here.", "good": True}
        self.assertEqual(self.empty({"badge": "good", "tone": "success"}), green)
        self.assertEqual(self.empty({}), green)
        self.assertIsNone(self.empty({"badge": "good", "tone": "success"}, visuals=[1]))
        for section in ({"badge": "poor", "tone": "danger"}, {"badge": "ok"}, {"badge": "ok", "tone": "warning", "no_action": " "}):
            self.assertEqual(self.empty(section), {"text": "This run gives no reason for no action.", "good": False})


if __name__ == "__main__":
    unittest.main()
