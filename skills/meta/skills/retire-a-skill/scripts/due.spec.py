#!/usr/bin/env python3
"""Tests for due.py. Run: python3 due.spec.py"""
import json
import os
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "due.py")
TODAY = "2026-12-31"


def run(root, store, today=TODAY, projects=None):
    projects = projects or tempfile.mkdtemp()
    return subprocess.run(
        ["python3", SCRIPT, "--root", root, "--store", store, "--projects", projects, "--today", today],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )


class Due(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.store = os.path.join(self.root, "skill-usage.jsonl")

    def skill(self, name, deprecated=None):
        path = os.path.join(self.root, "skills", "deprecated", "skills", name)
        os.makedirs(path)
        lines = ["---", f"name: {name}", "description: x"]
        if deprecated:
            lines.append(f"deprecated: {deprecated}")
        lines += ["---", "", f"# {name}", ""]
        with open(os.path.join(path, "SKILL.md"), "w") as f:
            f.write("\n".join(lines))
        return os.path.join(path, "SKILL.md")

    def write_store(self, data):
        with open(self.store, "w") as f:
            if isinstance(data, str):
                f.write(data)
                return
            n = 0
            for skill, count in data.items():
                for _ in range(count):
                    n += 1
                    f.write(json.dumps({"id": f"e{n}", "ts": "2026-11-20T00:00:00Z", "session": "s", "skill": skill, "kind": "model"}) + "\n")

    # C1
    def test_30_days_is_not_due_and_31_days_is_due(self):
        self.skill("thirty", "2026-12-01")
        self.skill("thirtyone", "2026-11-30")
        self.write_store({})
        r = run(self.root, self.store)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "thirtyone\t2026-11-30\t31\t0\n")

    def test_due_skills_are_listed_oldest_first(self):
        self.skill("newer", "2026-11-01")
        self.skill("older", "2026-10-01")
        self.write_store({})
        r = run(self.root, self.store)
        names = [line.split("\t")[0] for line in r.stdout.splitlines()]
        self.assertEqual(names, ["older", "newer"])

    # C2
    def test_due_skill_shows_its_call_count_and_unknown_shows_zero(self):
        self.skill("used", "2026-10-01")
        self.skill("unused", "2026-10-02")
        self.write_store({"used": 7, "other": 3})
        r = run(self.root, self.store)
        self.assertEqual(
            r.stdout,
            "used\t2026-10-01\t91\t7\nunused\t2026-10-02\t90\t0\n",
        )

    def live_skill(self, domain, name):
        path = os.path.join(self.root, "skills", domain, "skills", name)
        os.makedirs(path)
        with open(os.path.join(path, "SKILL.md"), "w") as f:
            f.write(f"---\nname: {name}\ndescription: x\n---\n")

    def test_a_call_to_a_live_skill_of_the_same_name_does_not_count(self):
        self.skill("checkpoint", "2026-10-01")
        self.live_skill("dev", "checkpoint")
        self.write_store({"dev:checkpoint": 4, "checkpoint": 1})
        r = run(self.root, self.store)
        self.assertEqual(r.stdout, "checkpoint\t2026-10-01\t91\t0\n")

    def test_calls_from_before_the_move_to_deprecated_count(self):
        self.skill("used", "2026-10-01")
        self.live_skill("primitives", "other")
        self.write_store({"primitives:used": 2, "used": 1})
        r = run(self.root, self.store)
        self.assertEqual(r.stdout, "used\t2026-10-01\t91\t3\n")

    def test_new_calls_in_the_transcripts_are_added_to_the_store_first(self):
        self.skill("used", "2026-10-01")
        self.write_store({"used": 1})
        projects = tempfile.mkdtemp()
        os.makedirs(os.path.join(projects, "p"))
        record = {
            "type": "assistant",
            "timestamp": "2026-12-01T00:00:00Z",
            "sessionId": "s",
            "uuid": "u1",
            "message": {"content": [{"type": "tool_use", "id": "toolu_new", "name": "Skill", "input": {"skill": "used"}}]},
        }
        with open(os.path.join(projects, "p", "a.jsonl"), "w") as f:
            f.write(json.dumps(record) + "\n")
        r = run(self.root, self.store, projects=projects)
        self.assertEqual(r.stdout, "used\t2026-10-01\t91\t2\n")
        with open(self.store) as f:
            self.assertEqual(len(f.read().splitlines()), 2)

    # C3
    def test_skill_with_no_deprecated_key_is_an_error_line(self):
        path = self.skill("undated")
        self.skill("dated", "2026-10-01")
        self.write_store({})
        r = run(self.root, self.store)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(
            r.stderr,
            f"error: {path}: no deprecated: key. Fix: add deprecated: YYYY-MM-DD to the frontmatter.\n",
        )
        self.assertEqual(r.stdout, "dated\t2026-10-01\t91\t0\n")

    def test_skill_with_bad_deprecated_date_is_an_error_line(self):
        path = self.skill("tbd", "TBD")
        self.skill("dated", "2026-10-01")
        self.write_store({})
        r = run(self.root, self.store)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stderr, f"error: {path}: bad deprecated: date 'TBD'\n")
        self.assertEqual(r.stdout, "dated\t2026-10-01\t91\t0\n")

    # C4
    def test_missing_store_gives_zero_counts(self):
        self.skill("gone", "2026-10-01")
        r = run(self.root, self.store)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "gone\t2026-10-01\t91\t0\n")

    def test_broken_store_gives_zero_counts(self):
        self.skill("gone", "2026-10-01")
        self.write_store("}}garbage\n")
        r = run(self.root, self.store)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "gone\t2026-10-01\t91\t0\n")

    def test_store_lines_that_are_not_events_give_zero_counts(self):
        self.skill("gone", "2026-10-01")
        self.write_store("[1, 2]\n{}\n")
        r = run(self.root, self.store)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "gone\t2026-10-01\t91\t0\n")

    def test_no_deprecated_skills_lists_nothing(self):
        r = run(self.root, self.store)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "")


# C5
class DueOnRealRepo(unittest.TestCase):
    def test_default_root_is_the_repo_and_every_line_has_four_fields(self):
        store = os.path.join(tempfile.mkdtemp(), "skill-usage.jsonl")
        r = subprocess.run(
            ["python3", SCRIPT, "--store", store, "--projects", tempfile.mkdtemp(), "--today", "2099-01-01"],
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        for line in r.stdout.splitlines():
            self.assertEqual(len(line.split("\t")), 4, line)


if __name__ == "__main__":
    unittest.main(verbosity=2)
