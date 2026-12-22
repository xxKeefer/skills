#!/usr/bin/env python3
"""Tests for usage.py. Run: python3 usage.spec.py"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usage.py")
TODAY = "2026-11-30"


class Usage(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.projects = os.path.join(self.dir, "projects")
        self.root = os.path.join(self.dir, "repo")
        self.store = os.path.join(self.dir, "usage.jsonl")
        os.makedirs(os.path.join(self.projects, "p"))
        self.n = 0

    def tearDown(self):
        shutil.rmtree(self.dir)

    def skill(self, domain, name):
        path = os.path.join(self.root, "skills", domain, "skills", name)
        os.makedirs(path)
        with open(os.path.join(path, "SKILL.md"), "w") as f:
            f.write(f"---\nname: {name}\ndescription: x\n---\n")

    def transcript(self, name, records):
        with open(os.path.join(self.projects, "p", name), "w") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")

    def tool(self, ts, skill, sid="s1"):
        self.n += 1
        return {
            "type": "assistant",
            "timestamp": ts,
            "sessionId": sid,
            "uuid": f"u{self.n}",
            "message": {
                "content": [
                    {"type": "tool_use", "id": f"toolu_{self.n}", "name": "Skill", "input": {"skill": skill}}
                ]
            },
        }

    def command(self, ts, skill, sid="s1"):
        self.n += 1
        return {
            "type": "user",
            "timestamp": ts,
            "sessionId": sid,
            "uuid": f"u{self.n}",
            "message": {"content": f"<command-message>x</command-message>\n<command-name>/{skill}</command-name>"},
        }

    def read(self, ts, path, sid="s1", cwd="/work/app"):
        self.n += 1
        return {
            "cwd": cwd,
            "type": "assistant",
            "timestamp": ts,
            "sessionId": sid,
            "uuid": f"u{self.n}",
            "message": {
                "content": [{"type": "tool_use", "id": f"toolu_{self.n}", "name": "Read", "input": {"file_path": path}}]
            },
        }

    def bash(self, ts, command, cwd="/work/app"):
        record = self.read(ts, "", cwd=cwd)
        record["message"]["content"][0].update(name="Bash", input={"command": command})
        return record

    def reads(self, *records):
        self.transcript("a.jsonl", records)
        return {k: v["read"] for k, v in self.rows(self.run_tool()).items()}

    def test_a_read_of_a_skill_file_counts_as_a_read_of_that_skill(self):
        self.skill("dev", "review")
        self.skill("dev", "spec")
        ts = "2026-11-20T01:00:00Z"
        self.assertEqual(
            self.reads(
                self.read(ts, "/x/skills/dev/skills/run/../review/SKILL.md"),
                self.read(ts, "/cache/xxkeefer-skills/dev/0.17.0/skills/run/../review/SKILL.md"),
                self.read(ts, "/x/skills/dev/skills/review/NOTES.md"),
            ),
            {"review": "2", "spec": "0"},
        )

    def test_a_shell_command_that_prints_a_skill_file_counts_as_a_read(self):
        self.skill("dev", "review")
        self.skill("dev", "spec")
        ts = "2026-11-20T01:00:00Z"
        self.assertEqual(
            self.reads(
                self.bash(ts, "cd /x && cat /x/skills/dev/skills/review/SKILL.md '/x/skills/dev/skills/spec/SKILL.md'"),
                self.bash(ts, "sed -n 1,40p /x/skills/dev/skills/review/SKILL.md"),
                self.bash(ts, "head -5 /x/skills/dev/skills/review/SKILL.md | wc -l"),
                self.bash(ts, "sed -i '' s/a/b/ /x/skills/dev/skills/spec/SKILL.md"),
                self.bash(ts, "git add /x/skills/dev/skills/spec/SKILL.md"),
            ),
            {"review": "3", "spec": "1"},
        )

    def test_a_shell_command_that_writes_a_skill_file_is_not_a_read(self):
        self.skill("dev", "review")
        self.skill("dev", "spec")
        ts, path = "2026-11-20T01:00:00Z", "/x/skills/dev/skills/review/SKILL.md"
        self.assertEqual(
            self.reads(
                self.bash(ts, f"cat > {path} <<EOF"),
                self.bash(ts, f"cat <<EOF >>{path}"),
                self.bash(ts, f"cat /x/skills/dev/skills/spec/SKILL.md > {path}"),
                self.bash(ts, f"sed -Ei s/a/b/ {path}"),
                self.bash(ts, f"sed --in-place s/a/b/ {path}"),
            ),
            {"review": "0", "spec": "1"},
        )

    def test_a_read_from_a_session_in_this_repo_or_a_worktree_of_it_does_not_count(self):
        self.skill("dev", "review")
        self.skill("dev", "persona-naming")
        self.git("init", "-q")
        root = os.path.realpath(self.root)
        ts, path = "2026-11-20T01:00:00Z", "/x/skills/dev/skills/review/SKILL.md"
        self.assertEqual(
            self.reads(
                self.read(ts, path, cwd=root),
                self.read(ts, path, cwd=root + "/skills"),
                self.read(ts, path, cwd=root + ".some-branch/docs"),
                self.read(ts, path, cwd=root + "-other"),
                self.read(ts, "/x/skills/dev/skills/persona-naming/SKILL.md", cwd=root),
            ),
            {"review": "1", "persona-naming": "1"},
        )

    def run_tool(self, *extra):
        return subprocess.run(
            [
                "python3",
                "-I",
                SCRIPT,
                "--projects",
                self.projects,
                "--store",
                self.store,
                "--root",
                self.root,
                "--today",
                TODAY,
                *extra,
            ],
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )

    def rows(self, r):
        lines = r.stdout.splitlines()
        header = lines[0].split("\t")
        return {l.split("\t")[0]: dict(zip(header, l.split("\t"))) for l in lines[1:]}

    def test_counts_tool_calls_and_typed_commands_under_the_bare_name(self):
        self.skill("engineering", "plan")
        self.transcript(
            "a.jsonl",
            [
                self.tool("2026-11-20T01:00:00Z", "engineering:plan"),
                self.tool("2026-11-21T01:00:00Z", "plan"),
                self.command("2026-11-22T01:00:00Z", "engineering:plan"),
            ],
        )
        r = self.run_tool()
        self.assertEqual(r.returncode, 0, r.stderr)
        row = self.rows(r)["plan"]
        self.assertEqual(row["all"], "3")
        self.assertEqual(row["typed"], "1")
        self.assertEqual(row["model"], "2")
        self.assertEqual(row["domain"], "engineering")

    def git(self, *args):
        subprocess.run(["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True)

    def delete_domain(self, domain):
        path = os.path.join(self.root, "skills", domain, ".claude-plugin")
        os.makedirs(path)
        with open(os.path.join(path, "plugin.json"), "w") as f:
            f.write("{}")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-qm", "add")
        shutil.rmtree(os.path.join(self.root, "skills", domain))
        self.git("add", "-A")
        self.git("commit", "-qm", "delete")

    def counts(self, r):
        return {f"{x['domain']}:{x['skill']}": x["all"] for x in (dict(zip(r.stdout.splitlines()[0].split("\t"), l.split("\t"))) for l in r.stdout.splitlines()[1:])}

    def test_two_skills_with_one_name_have_their_own_rows(self):
        self.skill("dev", "checkpoint")
        self.skill("deprecated", "checkpoint")
        self.skill("primitives", "grill")
        self.transcript(
            "a.jsonl",
            [
                self.tool("2026-11-20T01:00:00Z", "dev:checkpoint"),
                self.tool("2026-11-20T01:00:00Z", "checkpoint"),
                self.tool("2026-11-20T01:00:00Z", "primitives:checkpoint"),
            ],
        )
        self.assertEqual(self.counts(self.run_tool()), {"dev:checkpoint": "2", "deprecated:checkpoint": "1", "primitives:grill": "0"})

    def test_a_skill_that_moved_to_another_domain_keeps_its_calls(self):
        self.skill("dev", "fix")
        self.skill("scribe", "note")
        self.transcript("a.jsonl", [self.tool("2026-11-20T01:00:00Z", "scribe:fix")])
        self.assertEqual(self.counts(self.run_tool())["dev:fix"], "1")

    def test_a_call_to_a_deleted_domain_does_not_count_for_a_live_skill(self):
        self.skill("dev", "build")
        self.delete_domain("engineering")
        self.transcript("a.jsonl", [self.tool("2026-11-20T01:00:00Z", "engineering:build")])
        self.assertEqual(self.counts(self.run_tool()), {"dev:build": "0"})

    def test_reading_a_persona_or_principle_skill_file_counts_as_a_read(self):
        self.skill("engineering", "persona-naming")
        self.skill("engineering", "principle-small-steps")
        self.skill("engineering", "plan")
        self.transcript(
            "a.jsonl",
            [
                self.read("2026-11-20T01:00:00Z", "/x/skills/engineering/skills/persona-naming/SKILL.md"),
                self.read("2026-11-21T01:00:00Z", "/cache/engineering/3.9.0/skills/persona-naming/SKILL.md"),
                self.read("2026-11-22T01:00:00Z", "/x/skills/engineering/skills/principle-small-steps/SKILL.md"),
                self.read("2026-11-22T02:00:00Z", "/x/skills/engineering/skills/plan/SKILL.md"),
                self.read("2026-11-22T03:00:00Z", "/x/skills/engineering/skills/persona-naming/NOTES.md"),
            ],
        )
        rows = self.rows(self.run_tool())
        self.assertEqual((rows["persona-naming"]["all"], rows["persona-naming"]["read"]), ("2", "2"))
        self.assertEqual(rows["principle-small-steps"]["read"], "1")
        self.assertEqual(rows["plan"]["read"], "1")

    def test_skill_with_no_use_is_listed_with_zero(self):
        self.skill("engineering", "idle")
        self.transcript("a.jsonl", [])
        row = self.rows(self.run_tool())["idle"]
        self.assertEqual(row["all"], "0")
        self.assertEqual(row["last_used"], "-")
        self.assertEqual(row["idle_days"], "-")

    def test_built_in_commands_and_unknown_skills_are_ignored(self):
        self.skill("engineering", "plan")
        self.transcript("a.jsonl", [self.command("2026-11-20T01:00:00Z", "clear"), self.tool("2026-11-20T01:00:00Z", "ghost:plan")])
        self.assertEqual(self.rows(self.run_tool())["plan"]["all"], "0")
        self.assertEqual(list(self.rows(self.run_tool())), ["plan"])

    def test_windows_split_current_and_previous(self):
        self.skill("engineering", "plan")
        self.transcript(
            "a.jsonl",
            [
                self.tool("2026-11-25T00:00:00Z", "plan"),
                self.tool("2026-11-01T00:00:00Z", "plan"),
                self.tool("2026-10-15T00:00:00Z", "plan"),
                self.tool("2026-09-01T00:00:00Z", "plan"),
            ],
        )
        row = self.rows(self.run_tool("--days", "30"))["plan"]
        self.assertEqual((row["cur"], row["prev"], row["all"]), ("2", "1", "4"))
        self.assertEqual(row["last_used"], "2026-11-25")
        self.assertEqual(row["idle_days"], "5")

    def test_a_second_run_does_not_double_count(self):
        self.skill("engineering", "plan")
        self.transcript("a.jsonl", [self.tool("2026-11-25T00:00:00Z", "plan")])
        self.run_tool()
        row = self.rows(self.run_tool())["plan"]
        self.assertEqual(row["all"], "1")
        with open(self.store) as f:
            self.assertEqual(len(f.read().splitlines()), 1)

    def test_history_survives_when_the_transcript_is_deleted(self):
        self.skill("engineering", "plan")
        self.transcript("a.jsonl", [self.tool("2026-11-25T00:00:00Z", "plan")])
        self.run_tool()
        os.remove(os.path.join(self.projects, "p", "a.jsonl"))
        self.transcript("b.jsonl", [self.tool("2026-11-26T00:00:00Z", "plan")])
        row = self.rows(self.run_tool())["plan"]
        self.assertEqual(row["all"], "2")

    def test_a_record_with_no_timestamp_does_not_claim_the_id(self):
        self.skill("engineering", "plan")
        real = self.tool("2026-11-25T00:00:00Z", "plan")
        blob = {"type": "api-request-blob", "sessionId": "s1", "message": real["message"]}
        self.transcript("a.jsonl", [blob, real])
        row = self.rows(self.run_tool())["plan"]
        self.assertEqual(row["all"], "1")
        self.assertEqual(row["last_used"], "2026-11-25")
        with open(self.store) as f:
            self.assertEqual(len(f.read().splitlines()), 1)

    def test_a_stored_event_with_no_timestamp_is_replaced_by_the_real_one(self):
        self.skill("engineering", "plan")
        real = self.tool("2026-11-25T00:00:00Z", "plan")
        with open(self.store, "w") as f:
            f.write(json.dumps({"id": "toolu_1", "ts": "", "session": "s1", "skill": "plan", "kind": "model"}) + "\n")
        self.transcript("a.jsonl", [real])
        row = self.rows(self.run_tool())["plan"]
        self.assertEqual(row["all"], "1")
        self.assertEqual(row["last_used"], "2026-11-25")

    def test_events_older_than_ninety_days_leave_the_store_and_stay_out(self):
        self.skill("engineering", "plan")
        old = {"id": "old", "ts": "2026-08-31T00:00:00Z", "session": "s1", "skill": "plan", "kind": "model"}
        edge = {"id": "edge", "ts": "2026-09-01T00:00:00Z", "session": "s1", "skill": "plan", "kind": "model"}
        with open(self.store, "w") as f:
            f.write(json.dumps(old) + "\n" + json.dumps(edge) + "\n")
        self.transcript(
            "a.jsonl",
            [self.tool("2026-08-01T00:00:00Z", "plan"), self.tool("2026-11-25T00:00:00Z", "plan")],
        )
        row = self.rows(self.run_tool())["plan"]
        self.assertEqual(row["all"], "2")
        with open(self.store) as f:
            ids = [json.loads(l)["id"] for l in f.read().splitlines()]
        self.assertEqual(sorted(ids), ["edge", "toolu_2"])

    def test_rows_sort_least_used_first(self):
        self.skill("engineering", "busy")
        self.skill("engineering", "quiet")
        self.transcript("a.jsonl", [self.tool("2026-11-25T00:00:00Z", "busy")])
        names = [l.split("\t")[0] for l in self.run_tool().stdout.splitlines()[1:]]
        self.assertEqual(names, ["quiet", "busy"])

    def test_malformed_lines_are_skipped(self):
        self.skill("engineering", "plan")
        path = os.path.join(self.projects, "p", "a.jsonl")
        with open(path, "w") as f:
            f.write("not json\n")
            f.write(json.dumps(self.tool("2026-11-25T00:00:00Z", "plan")) + "\n")
        row = self.rows(self.run_tool())["plan"]
        self.assertEqual(row["all"], "1")

    def test_store_lines_that_are_not_events_are_skipped(self):
        self.skill("engineering", "plan")
        self.transcript("a.jsonl", [self.tool("2026-11-25T00:00:00Z", "plan")])
        with open(self.store, "w") as f:
            f.write("[1, 2]\n{}\n}}garbage\n")
        r = self.run_tool()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rows(r)["plan"]["all"], "1")


if __name__ == "__main__":
    unittest.main()
