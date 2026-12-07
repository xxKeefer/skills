#!/usr/bin/env python3
import contextlib
import io
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scorecard

G = "\U0001F7E9"
Y = "\U0001F7E8"
R = "\U0001F7E5"
E = "⬜"


def run(radius="good", complexity="good", damage="good", depth="good", coupling="good", tests="good"):
    argv = [
        "--radius", radius, "--complexity", complexity, "--damage", damage,
        "--depth", depth, "--coupling", coupling, "--tests", tests,
    ]
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = scorecard.main(argv)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue()


class Squares(unittest.TestCase):
    def test_risk_column(self):
        for score, squares in (("good", G * 3), ("ok", Y * 2 + E), ("poor", R + E * 2)):
            code, out = run(radius=score)
            self.assertEqual(code, 0)
            self.assertIn("Radius " + squares, json.loads(out)["table"])

    def test_excellence_column(self):
        for score, squares in (("good", G * 3), ("ok", Y * 2 + E), ("poor", R + E * 2)):
            code, out = run(depth=score)
            self.assertEqual(code, 0)
            self.assertIn("Depth " + squares, json.loads(out)["table"])

    def test_mixed_example(self):
        code, out = run("good", "ok", "poor", "ok", "good", "poor")
        table = json.loads(out)["table"]
        self.assertIn("Radius " + G * 3, table)
        self.assertIn("Complexity " + Y * 2 + E, table)
        self.assertIn("Damage " + R + E * 2, table)
        self.assertIn("Depth " + Y * 2 + E, table)
        self.assertIn("Coupling " + G * 3, table)
        self.assertIn("Tests " + R + E * 2, table)

    def test_table_shape(self):
        _, out = run()
        lines = json.loads(out)["table"].splitlines()
        self.assertEqual(lines[0], "| Risk | Excellence |")
        self.assertEqual(len(lines), 5)


class Invalid(unittest.TestCase):
    def test_bad_score_exits_nonzero_no_output(self):
        code, out = run(radius="extreme")
        self.assertNotEqual(code, 0)
        self.assertEqual(out, "")

    def test_empty_score(self):
        code, out = run(tests="")
        self.assertNotEqual(code, 0)
        self.assertEqual(out, "")


class Charts(unittest.TestCase):
    def test_two_svgs_three_axes(self):
        _, out = run()
        data = json.loads(out)
        for key, labels in (("risk_svg", ("Radius", "Complexity", "Damage")),
                            ("excellence_svg", ("Depth", "Coupling", "Tests"))):
            svg = data[key]
            self.assertEqual(svg.count("<svg"), 1)
            for label in labels:
                self.assertEqual(svg.count(">" + label + "<"), 1)


    def test_good_draws_the_largest_shape_on_both_charts(self):
        def outer_point(svg):
            return re.search(r'<polygon points="(\S+) [^"]*" fill="rgba', svg).group(1)

        best = json.loads(run()[1])
        worst = json.loads(run("poor", "poor", "poor", "poor", "poor", "poor")[1])
        for key in ("risk_svg", "excellence_svg"):
            self.assertEqual(outer_point(best[key]), "120.0,40.0")
            self.assertNotEqual(outer_point(worst[key]), "120.0,40.0")


class Split(unittest.TestCase):
    def split(self, **kw):
        return json.loads(run(**kw)[1])["split"]

    def test_decision_table(self):
        self.assertTrue(self.split(radius="poor"))
        self.assertTrue(self.split(complexity="poor"))
        self.assertTrue(self.split(radius="poor", complexity="poor"))
        self.assertFalse(self.split(radius="ok", complexity="ok"))
        self.assertFalse(self.split(damage="poor"))


if __name__ == "__main__":
    unittest.main()
