#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check_dependencies.py")
REAL_TOOLS = os.path.join(HERE, "..", "tools.json")

PRESENT = {"name": "present", "probe": ["true"], "kind": "hard", "needed_by": "all", "install": {"nix": "pkgs.coreutils"}}
GONE_HARD = {"name": "gone-hard", "probe": ["no-such-tool-xyz"], "kind": "hard", "needed_by": "/a", "install": {"nix": "pkgs.hardthing", "other": "brew install hardbrew"}}
GONE_SOFT = {"name": "gone-soft", "probe": ["no-such-tool-xyz"], "kind": "soft", "needed_by": "/b", "install": {"nix": "pkgs.softthing"}}


def run(tc, tools):
    d = tempfile.mkdtemp()
    tc.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
    path = os.path.join(d, "tools.json")
    with open(path, "w") as f:
        json.dump(tools, f)
    return subprocess.run([sys.executable, "-I", SCRIPT, path], capture_output=True, text=True)


class CheckDependencies(unittest.TestCase):
    def test_all_present_exits_zero(self):
        r = run(self, [PRESENT])
        self.assertEqual(r.returncode, 0)
        self.assertIn("ok", r.stdout)
        self.assertIn("present", r.stdout)

    def test_missing_hard_tool_exits_one(self):
        r = run(self, [PRESENT, GONE_HARD])
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing", r.stdout)
        self.assertIn("gone-hard", r.stdout)

    def test_missing_soft_tool_exits_zero(self):
        r = run(self, [PRESENT, GONE_SOFT])
        self.assertEqual(r.returncode, 0)
        self.assertIn("gone-soft", r.stdout)
        self.assertIn("missing", r.stdout)

    def test_missing_tool_shows_each_install_hint(self):
        r = run(self, [GONE_HARD])
        self.assertIn("pkgs.hardthing", r.stdout)
        self.assertIn("brew install hardbrew", r.stdout)

    def test_shipped_tools_file_is_well_formed(self):
        with open(REAL_TOOLS) as f:
            tools = json.load(f)
        names = [t["name"] for t in tools]
        self.assertEqual(len(names), len(set(names)))
        for t in tools:
            self.assertIn(t["kind"], ("hard", "soft"))
            self.assertTrue(t["probe"])
            self.assertTrue(t["needed_by"])
            self.assertIn("nix", t["install"])


if __name__ == "__main__":
    unittest.main()
