#!/usr/bin/env python3
"""Check that every HTML producer carries the brand tokens, fonts, and icons. Run: python3 brand.spec.py"""
import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[4]
BRAND = SKILLS / "primitives" / "skills" / "write-report"
PRODUCERS = [
    BRAND / "template.html",
    SKILLS / "journal" / "skills" / "bulletin" / "template.html",
    SKILLS / "journal" / "skills" / "broadsheet" / "template.html",
    SKILLS / "meta" / "skills" / "zsh-insights" / "scripts" / "zsh_insights.py",
    SKILLS / "utility" / "skills" / "triage-dir" / "scripts" / "triage_dir.py",
]
USAGE = SKILLS / "meta" / "skills" / "skill-usage-report" / "scripts" / "usage_report.py"
OLD_HEX = re.compile(r"#(?:fdfcfa|fbf8f1|17151c|6d28d9|8a2b1d|f4f2f7|f0ebe0|222222|222|ddd|4a7bd0|c0392b|d68910|1e8449|15803d|b91c1c|b45309|1d4ed8)\b", re.I)


def lines(path):
    return [l.strip() for l in path.read_text().splitlines() if l.strip()]


class Brand(unittest.TestCase):
    def test_every_producer_carries_the_token_block(self):
        tokens = [l for l in lines(BRAND / "brand.css") if l.startswith("--") or l.startswith("color-scheme")]
        for path in PRODUCERS:
            have = set(lines(path))
            for line in tokens:
                self.assertIn(line, have, f"{path.name}: missing {line}")

    def test_every_producer_loads_the_phosphor_stylesheet(self):
        for path in PRODUCERS:
            self.assertIn("@phosphor-icons/web@2.1.1/src/regular/style.css", path.read_text(), path.name)

    def test_every_producer_declares_both_colour_schemes(self):
        for path in PRODUCERS:
            self.assertIn('name="color-scheme" content="light dark"', path.read_text().replace("'", '"'), path.name)

    def test_no_producer_keeps_an_old_colour(self):
        for path in [*PRODUCERS, USAGE]:
            self.assertIsNone(OLD_HEX.search(path.read_text()), path.name)


if __name__ == "__main__":
    unittest.main()
