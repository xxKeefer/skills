#!/usr/bin/env python3
"""Tests for panel.py. Run: python3 panel.spec.py"""
import os
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "panel.py")


def file_diff(path, added=0, removed=0, context=0):
    lines = [f"diff --git a/{path} b/{path}", "index 1111111..2222222 100644", f"--- a/{path}", f"+++ b/{path}",
             f"@@ -1,{removed + context} +1,{added + context} @@"]
    lines += [" same"] * context
    lines += ["-old"] * removed
    lines += ["+new"] * added
    return "\n".join(lines) + "\n"


class Size(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def panel(self, *diffs):
        patch = os.path.join(self.dir, "diff.patch")
        files = os.path.join(self.dir, "files.txt")
        with open(patch, "w") as f:
            f.write("".join(diffs))
        with open(files, "w") as f:
            f.write("")
        r = subprocess.run(["python3", SCRIPT, files, patch], capture_output=True, text=True,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        return [line for line in r.stdout.splitlines() if line.startswith("size:")]

    # C8
    def test_counts_added_and_removed_lines_and_not_context(self):
        self.assertEqual(self.panel(file_diff("src/a.ts", added=3, removed=2, context=5)),
                         ["size: 5 changed lines"])

    def test_header_lines_do_not_count(self):
        diff = file_diff("src/a.ts", added=1).replace("+new", "+++ new")
        diff += file_diff("src/b.ts", removed=1).replace("-old", "--- old")
        self.assertEqual(self.panel(diff), ["size: 2 changed lines"])

    def test_test_lines_count(self):
        self.assertEqual(self.panel(file_diff("src/a.spec.ts", added=4)), ["size: 4 changed lines"])

    def test_lockfiles_do_not_count(self):
        locks = ["package-lock.json", "app/yarn.lock", "pnpm-lock.yaml", "Cargo.lock", "go.sum", "poetry.lock"]
        diffs = [file_diff(p, added=50) for p in locks]
        self.assertEqual(self.panel(*diffs, file_diff("src/a.ts", added=1)), ["size: 1 changed lines"])

    def test_generated_files_do_not_count(self):
        generated = ["src/api.generated.ts", "src/generated/client.ts", "dist/app.min.js"]
        diffs = [file_diff(p, added=50) for p in generated]
        self.assertEqual(self.panel(*diffs, file_diff("src/a.ts", added=1)), ["size: 1 changed lines"])

    def test_snapshots_do_not_count(self):
        snaps = ["src/__snapshots__/a.spec.ts.snap", "src/b.snap"]
        diffs = [file_diff(p, added=50) for p in snaps]
        self.assertEqual(self.panel(*diffs, file_diff("src/a.ts", added=1)), ["size: 1 changed lines"])

    def test_400_lines_is_not_over_the_limit(self):
        self.assertEqual(self.panel(file_diff("src/a.ts", added=200, removed=200)), ["size: 400 changed lines"])

    def test_401_lines_is_over_the_limit(self):
        self.assertEqual(self.panel(file_diff("src/a.ts", added=201, removed=200)),
                         ["size: 401 changed lines, over limit"])

    def test_empty_patch_is_zero_lines(self):
        self.assertEqual(self.panel(""), ["size: 0 changed lines"])


if __name__ == "__main__":
    unittest.main()
