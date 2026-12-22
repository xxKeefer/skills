#!/usr/bin/env python3
"""Tests for usage_report.py. Run: python3 usage_report.spec.py"""
import datetime
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "usage_report.py"
WRITER = HERE.parents[3] / "primitives" / "skills" / "write-report" / "scripts" / "write_report.py"
CHECKER = HERE.parents[3] / "primitives" / "skills" / "write-report" / "scripts" / "check_report.py"
TODAY = datetime.date(2026, 11, 30)

spec = importlib.util.spec_from_file_location("usage_report", SCRIPT)
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


def days_ago(n):
    return (TODAY - datetime.timedelta(days=n)).isoformat()


class Pure(unittest.TestCase):
    def test_ago_says_no_from_30_days(self):
        self.assertEqual(report.ago(TODAY - datetime.timedelta(days=30), TODAY), "No")
        self.assertEqual(report.ago(TODAY - datetime.timedelta(days=29), TODAY), "29 days ago")
        self.assertEqual(report.ago(TODAY - datetime.timedelta(days=1), TODAY), "1 day ago")
        self.assertEqual(report.ago(TODAY, TODAY), "today")

    def test_split_counts_sorts_skills_into_the_four_kinds_and_drops_future_skills(self):
        start, end = datetime.date(2026, 11, 1), datetime.date(2026, 11, 30)
        born = {
            "old-used": datetime.date(2026, 3, 1),
            "old-idle": datetime.date(2026, 3, 1),
            "new-used": datetime.date(2026, 11, 10),
            "new-idle": datetime.date(2026, 11, 11),
            "future": datetime.date(2026, 12, 5),
        }
        calls = {
            "old-used": [datetime.date(2026, 11, 5)],
            "old-idle": [datetime.date(2026, 10, 5)],
            "new-used": [datetime.date(2026, 11, 20)],
            "new-idle": [],
            "future": [],
        }
        counts = report.split_counts(list(born), born, calls, start, end)
        self.assertEqual(
            dict(counts),
            {("Existing", True): 1, ("Existing", False): 1, ("Added", True): 1, ("Added", False): 1},
        )


class Cli(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.root = os.path.join(self.dir, "repo")
        self.projects = os.path.join(self.dir, "projects", "p")
        self.store = os.path.join(self.dir, "usage.jsonl")
        self.plugins = os.path.join(self.dir, "installed_plugins.json")
        self.user_skills = os.path.join(self.dir, "user-skills")
        self.shared = Path(self.dir, "vault", "skill-usage")
        self.machine = Path(self.dir, "skill-usage.machine")
        self.expected = Path(self.dir, "expected_use.json")
        self.expected.write_text("{}")
        os.makedirs(self.projects)
        os.makedirs(self.root)
        os.makedirs(os.path.join(self.root, ".claude-plugin"))
        Path(self.root, ".claude-plugin", "marketplace.json").write_text('{"name": "mine-market"}')
        self.git("init", "-q")
        self.n = 0

    def tearDown(self):
        shutil.rmtree(self.dir)

    def git(self, *args, date=None):
        env = {**os.environ}
        if date:
            env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{date}T12:00:00"
        subprocess.run(
            ["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@t", *args],
            check=True,
            capture_output=True,
            env=env,
        )

    def skill(self, domain, name, added, description="Does the thing. Use when asked."):
        path = Path(self.root, "skills", domain, "skills", name)
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {description}\n---\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", f"add {name}", date=added)

    def touch(self, domain, name, date):
        path = Path(self.root, "skills", domain, "skills", name, "SKILL.md")
        path.write_text(path.read_text() + "\nmore\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", f"edit {name}", date=date)

    def call(self, skill, date):
        self.n += 1
        record = {
            "type": "assistant",
            "timestamp": f"{date}T01:00:00Z",
            "sessionId": "s",
            "uuid": f"u{self.n}",
            "message": {
                "content": [{"type": "tool_use", "id": f"t{self.n}", "name": "Skill", "input": {"skill": skill}}]
            },
        }
        with open(os.path.join(self.projects, "a.jsonl"), "a") as f:
            f.write(json.dumps(record) + "\n")

    def read(self, path, date):
        self.n += 1
        record = {
            "type": "assistant",
            "timestamp": f"{date}T01:00:00Z",
            "sessionId": "s",
            "uuid": f"u{self.n}",
            "message": {"content": [{"type": "tool_use", "id": f"t{self.n}", "name": "Read", "input": {"file_path": path}}]},
        }
        with open(os.path.join(self.projects, "a.jsonl"), "a") as f:
            f.write(json.dumps(record) + "\n")

    def plugin(self, name, market, skills, installed=True):
        install = Path(self.dir, "cache", market, name)
        for skill in skills:
            folder = install / "skills" / skill
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "SKILL.md").write_text(f"---\nname: {skill}\ndescription: x\n---\n")
        if not installed:
            shutil.rmtree(install)
        try:
            data = json.loads(Path(self.plugins).read_text())
        except OSError:
            data = {"version": 2, "plugins": {}}
        data["plugins"][f"{name}@{market}"] = [{"scope": "user", "installPath": str(install), "version": "1.0.0"}]
        Path(self.plugins).write_text(json.dumps(data))

    def loose(self, name):
        folder = Path(self.user_skills, name)
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: x\n---\n")

    def third_party_fixture(self):
        self.fixture()
        self.plugin("mine", "mine-market", ["plan"])
        self.plugin("tools", "other-market", ["sharp", "dull"])
        self.plugin("gone", "other-market", ["lost"], installed=False)
        self.loose("plan")
        self.loose("handy")
        self.call("tools:sharp", days_ago(2))
        self.call("tools:sharp", days_ago(20))
        self.call("handy", days_ago(1))
        self.call("plan", days_ago(3))
        self.call("clear", days_ago(1))
        self.call("ghost:thing", days_ago(1))
        self.call("gone:lost", days_ago(1))

    def third_party_rows(self):
        visuals = self.data()["run"]["visuals"]
        html = next(v["html"] for v in visuals if v["question"] == "Which third party skills did you use?")
        rows = {}
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
            if cells:
                rows[cells[1]] = [cells[0], *cells[2:]]
        return html, rows

    def run_tool(self, *extra):
        return subprocess.run(
            [
                "python3",
                "-I",
                str(SCRIPT),
                "--projects",
                os.path.dirname(self.projects),
                "--store",
                self.store,
                "--root",
                self.root,
                "--today",
                TODAY.isoformat(),
                "--plugins",
                self.plugins,
                "--user-skills",
                self.user_skills,
                "--expected",
                str(self.expected),
                *extra,
            ],
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )

    def data(self):
        r = self.run_tool("--json", "-")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def fixture(self):
        self.skill("engineering", "plan", "2026-03-01", "Turn a ticket into a plan. Use when asked.")
        self.skill("engineering", "idle", "2026-03-01")
        self.skill("engineering", "fresh", days_ago(5))
        self.skill("engineering", "persona-a11y", "2026-03-01")
        self.skill("scribe", "note", "2026-03-01")
        self.touch("engineering", "plan", days_ago(3))
        self.call("engineering:plan", days_ago(2))
        self.call("plan", days_ago(40))
        self.call("fresh", days_ago(1))

    def delete_domain(self, domain):
        path = Path(self.root, "skills", domain, ".claude-plugin")
        path.mkdir(parents=True)
        (path / "plugin.json").write_text("{}")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "add domain")
        shutil.rmtree(Path(self.root, "skills", domain))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "delete domain")

    def deleted_rows(self):
        visuals = self.data()["run"]["visuals"]
        found = [v["html"] for v in visuals if v.get("section") == "Deleted skills"]
        cells = [re.findall(r"<td[^>]*>(.*?)</td>", row, re.S) for row in re.findall(r"<tr[^>]*>(.*?)</tr>", "".join(found), re.S)]
        return {c[0]: c[1:] for c in cells if c}

    def test_calls_to_a_deleted_domain_or_skill_get_their_own_table(self):
        self.fixture()
        self.delete_domain("developer")
        self.call("developer:plan", days_ago(2))
        self.call("developer:plan", days_ago(20))
        self.call("scribe:handoff", days_ago(2))
        self.assertEqual(self.deleted_rows(), {"developer:plan": ["1", "2"], "scribe:handoff": ["1", "1"]})
        used = next(v["html"] for v in self.data()["run"]["visuals"] if v["question"] == "Used Skills")
        self.assertNotRegex(used, r"<td[^>]*>[23]</td><td[^>]*>0</td><td[^>]*>plan</td>")

    def test_no_deleted_calls_gives_no_deleted_section(self):
        self.fixture()
        self.assertEqual(self.deleted_rows(), {})

    def test_two_skills_with_one_name_show_in_their_own_domains(self):
        self.fixture()
        self.skill("scribe", "plan", "2026-03-01")
        run = self.data()["run"]
        self.assertIn("of 6 skills in the last 7 days", run["answer"])
        stale = next(v["html"] for v in run["visuals"] if v["question"] == "Stale Skills" and v["section"] == "scribe")
        self.assertIn(">plan<", stale)

    def test_the_domains_flag_does_not_change_who_owns_a_call(self):
        self.fixture()
        self.skill("deprecated", "plan", "2026-03-01")
        self.call("plan", days_ago(1))
        r = self.run_tool("--json", "-", "--domains", "deprecated")
        self.assertIn("0 of 1 skills in the last 7 days", json.loads(r.stdout)["run"]["answer"])

    def shared_run(self, *extra):
        r = self.run_tool("--json", "-", "--shared", str(self.shared), "--machine-file", str(self.machine), *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["run"]

    def other_machine(self, name, *events):
        self.shared.mkdir(parents=True, exist_ok=True)
        lines = [e if isinstance(e, str) else json.dumps(dict(zip(("id", "ts", "skill", "kind"), e))) for e in events]
        (self.shared / f"{name}.jsonl").write_text("".join(f"{l}\n" for l in lines))

    def used(self, run, section="engineering"):
        found = [v["html"] for v in run["visuals"] if v["question"] == "Used Skills" and v["section"] == section]
        rows = [re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S) for row in re.findall(r"<tr[^>]*>(.*?)</tr>", "".join(found), re.S)]
        return rows

    def test_each_machine_writes_its_own_file_with_no_session_id(self):
        self.fixture()
        self.machine.write_text("work\n")
        self.other_machine("home", ("h1", days_ago(1), "scribe:note", "typed"))
        before = (self.shared / "home.jsonl").read_text()
        self.shared_run()
        self.assertEqual((self.shared / "home.jsonl").read_text(), before)
        events = [json.loads(l) for l in (self.shared / "work.jsonl").read_text().splitlines()]
        self.assertEqual(len(events), 3)
        self.assertEqual({tuple(e) for e in events}, {("id", "ts", "skill", "kind")})
        self.assertEqual(sorted(p.name for p in self.shared.iterdir()), ["home.jsonl", "work.jsonl"])

    def test_the_report_has_one_column_for_each_machine(self):
        self.fixture()
        self.machine.write_text("work")
        self.other_machine("home", ("h1", days_ago(1), "engineering:plan", "typed"), ("h2", days_ago(1), "engineering:idle", "read"))
        run = self.shared_run()
        rows = self.used(run)
        self.assertEqual(rows[0][:6], ["", "Called", "Read", "home", "work", "Skill name"])
        counts = {r[5]: r[1:5] for r in rows[1:]}
        self.assertEqual(counts, {"plan": ["2", "0", "1", "1"], "fresh": ["1", "0", "0", "1"], "idle": ["0", "1", "1", "0"]})

    def test_an_event_in_two_machine_files_counts_once(self):
        self.fixture()
        self.machine.write_text("work")
        self.other_machine("home", ("t1", days_ago(2), "engineering:plan", "model"))
        counts = {r[5]: r[1:5] for r in self.used(self.shared_run())[1:]}
        self.assertEqual(counts["plan"], ["1", "0", "0", "1"])

    def test_bad_machine_files_do_not_stop_the_run(self):
        self.fixture()
        self.machine.write_text("work")
        self.other_machine("empty")
        self.other_machine("broken", "}}garbage", "[1]", '{"id": "x", "skill": "plan"}', ("b1", days_ago(1), "engineering:idle", "typed"))
        counts = {r[6]: r[1:6] for r in self.used(self.shared_run())[1:]}
        self.assertEqual(counts["idle"], ["1", "0", "1", "0", "0"])

    def test_events_older_than_ninety_days_leave_the_machine_file(self):
        self.fixture()
        self.machine.write_text("work")
        self.other_machine("work", ("old", days_ago(91), "plan", "typed"))
        self.shared_run()
        self.assertNotIn('"old"', (self.shared / "work.jsonl").read_text())

    def test_shared_with_no_machine_name_exits_1_and_names_the_file(self):
        self.fixture()
        for text in (None, "", "../home"):
            if text is not None:
                self.machine.write_text(text)
            r = self.run_tool("--json", "-", "--shared", str(self.shared), "--machine-file", str(self.machine))
            self.assertEqual(r.returncode, 1)
            self.assertIn(str(self.machine), r.stderr)
        self.assertFalse(self.shared.exists())

    def stale(self, run):
        return [v["section"] for v in run["visuals"] if v["question"] == "Stale Skills"]

    def test_a_rare_domain_has_no_stale_table_and_no_red_dot(self):
        self.fixture()
        self.expected.write_text('{"engineering": "rare"}')
        run = self.data()["run"]
        self.assertEqual(self.stale(run), ["scribe"])
        self.assertNotIn("🔴", json.dumps([v for v in run["visuals"] if v.get("section") == "engineering"], ensure_ascii=False))
        self.assertIn("Low use is normal here.", run["sections"][0]["summary"])

    def test_a_home_domain_is_not_judged_until_the_home_machine_has_a_store(self):
        self.fixture()
        self.machine.write_text("work")
        self.expected.write_text('{"scribe": "home"}')
        self.assertEqual(self.stale(self.data()["run"]), ["engineering"])
        run = self.shared_run()
        self.assertEqual(self.stale(run), ["engineering"])
        self.assertIn("No counts from the home machine yet.", run["sections"][1]["summary"])
        self.other_machine("home")
        self.assertEqual(self.stale(self.shared_run()), ["engineering", "scribe"])

    def test_a_home_domain_is_judged_on_the_calls_of_both_machines(self):
        self.fixture()
        self.machine.write_text("work")
        self.expected.write_text('{"scribe": "home"}')
        self.other_machine("home", ("h1", days_ago(1), "scribe:note", "typed"))
        run = self.shared_run()
        self.assertEqual(self.stale(run), ["engineering"])
        self.assertEqual([r[5] for r in self.used(run, "scribe")[1:]], ["note"])

    def test_the_shipped_expected_use_names_only_domains_that_exist(self):
        shipped = json.loads((HERE / "expected_use.json").read_text())
        self.assertLessEqual(set(shipped), {p.name for p in HERE.parents[3].iterdir()})
        self.assertLessEqual(set(shipped.values()), {"rare", "home"})

    def test_json_has_no_rows_and_no_prompt_skill(self):
        self.fixture()
        doc = self.data()
        self.assertNotIn("skill", doc)
        self.assertNotIn("rows", doc["run"])

    def test_answer_counts_skills_called_in_each_window(self):
        self.fixture()
        answer = self.data()["run"]["answer"]
        self.assertIn("2 of 5 skills in the last 7 days", answer)
        self.assertIn("and 2 in the last 30", answer)

    def test_persona_and_principle_skills_are_counted(self):
        self.fixture()
        self.read("/x/skills/engineering/skills/persona-a11y/SKILL.md", days_ago(1))
        text = json.dumps(self.data())
        self.assertIn("persona-a11y", text)
        self.assertIn("3 of 5 skills in the last 7 days", self.data()["run"]["answer"])

    def test_a_skill_that_is_only_read_by_path_is_used_and_not_stale(self):
        self.fixture()
        self.read("/x/skills/engineering/skills/idle/SKILL.md", days_ago(1))
        self.read("/x/skills/engineering/skills/idle/SKILL.md", days_ago(2))
        visuals = [v for v in self.data()["run"]["visuals"] if v.get("section") == "engineering"]
        used = next(v["html"] for v in visuals if v["question"] == "Used Skills")
        self.assertRegex(used, r"<th[^>]*>Called</th><th[^>]*>Read</th>")
        self.assertRegex(used, r"<td[^>]*>0</td><td[^>]*>2</td><td[^>]*>idle</td>")
        self.assertNotIn(">idle<", "".join(v["html"] for v in visuals if v["question"] == "Stale Skills"))

    def test_a_read_of_a_third_party_skill_file_is_not_a_call(self):
        self.third_party_fixture()
        self.read("/cache/other-market/tools/1.0.0/skills/dull/SKILL.md", days_ago(1))
        _, rows = self.third_party_rows()
        self.assertEqual(rows["tools:dull"][1:], ["0", "0"])

    def test_each_domain_gets_a_section_largest_domain_first(self):
        self.fixture()
        run = self.data()["run"]
        self.assertEqual([s["name"] for s in run["sections"]], ["engineering", "scribe"])
        self.assertIn("You called 2 of 4 engineering skills in the last 7 days", run["sections"][0]["summary"])
        used = next(v for v in run["visuals"] if v["question"] == "Used Skills")
        self.assertEqual(used["section"], "engineering")
        self.assertFalse(any(v["question"].startswith("Domain:") for v in run["visuals"]))

    def test_called_skills_go_to_used_and_the_rest_to_stale(self):
        self.fixture()
        visuals = self.data()["run"]["visuals"]
        used = [v for v in visuals if v["question"] == "Used Skills"]
        stale = [v for v in visuals if v["question"] == "Stale Skills"]
        self.assertEqual(len(used), 1)
        self.assertIn(">plan<", used[0]["html"])
        self.assertIn(">fresh<", used[0]["html"])
        self.assertNotIn(">idle<", used[0]["html"])
        self.assertEqual(len(stale), 2)
        self.assertTrue(any(">idle<" in v["html"] for v in stale))
        self.assertTrue(any(">note<" in v["html"] for v in stale))

    def test_dots_added_and_modified_columns(self):
        self.fixture()
        html = next(v["html"] for v in self.data()["run"]["visuals"] if v["question"] == "Used Skills")
        self.assertIn("🟢", html)
        self.assertIn("🔵", html)
        self.assertIn("5 days ago", html)
        self.assertIn("3 days ago", html)
        self.assertIn("Turn a ticket into a plan.", html)
        self.assertNotIn("Use when asked", html)

    def test_stale_existing_skill_gets_a_red_dot(self):
        self.fixture()
        html = next(v["html"] for v in self.data()["run"]["visuals"] if v["question"] == "Stale Skills")
        self.assertIn("🔴", html)

    def test_data_gap_is_named_when_history_starts_late(self):
        self.fixture()
        meta = self.data()["run"]["meta"]
        self.assertIn(days_ago(40), meta["Data gap"])

    def test_pie_legend_orders_existing_used_then_added_used_then_the_unused_kinds(self):
        self.fixture()
        html = next(v["html"] for v in self.data()["run"]["visuals"] if v["question"].startswith("Last 7 days"))
        order = [html.index(label) for label in ("Existing, used", "Added, used", "Existing, not used", "Added, not used")]
        self.assertEqual(order, sorted(order))

    def test_html_output_passes_the_report_check(self):
        self.fixture()
        out = os.path.join(self.dir, "out", "usage.html")
        r = self.run_tool("--html", out, "--writer", str(WRITER))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(out))
        check = subprocess.run(["python3", str(CHECKER), out], capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_no_output_flag_is_an_error(self):
        self.fixture()
        r = self.run_tool()
        self.assertEqual(r.returncode, 2)

    def test_third_party_section_follows_the_last_domain(self):
        self.third_party_fixture()
        run = self.data()["run"]
        self.assertEqual([s["name"] for s in run["sections"]][-2:], ["scribe", "Third party"])
        self.assertIn("Skills: ", run["sections"][-1]["summary"])
        self.assertEqual(run["visuals"][-1]["section"], "Third party")

    def test_third_party_table_lists_installed_skills_with_7_and_30_day_counts(self):
        self.third_party_fixture()
        html, rows = self.third_party_rows()
        self.assertEqual(rows["tools:sharp"][1:], ["1", "2"])
        self.assertEqual(rows["tools:dull"][1:], ["0", "0"])
        self.assertEqual(rows["handy"][1:], ["1", "1"])
        self.assertIn("<th", html)
        self.assertIn("Last 7 days", html)
        self.assertIn("Last 30 days", html)

    def test_third_party_table_is_open_and_sorted_by_30_day_count(self):
        self.third_party_fixture()
        html, rows = self.third_party_rows()
        self.assertNotIn("<details", html)
        self.assertEqual(list(rows), ["tools:sharp", "handy", "plan", "tools:dull"])

    def test_builtins_and_uninstalled_skills_are_dropped(self):
        self.third_party_fixture()
        html, rows = self.third_party_rows()
        text = json.dumps(self.data())
        for name in ("clear", "ghost:thing", "gone:lost", "lost"):
            self.assertNotIn(f">{name}<", html)
            self.assertNotIn(name, rows)
        self.assertNotIn("ghost", text)

    def test_the_marketplace_of_the_repo_is_not_third_party(self):
        self.third_party_fixture()
        _, rows = self.third_party_rows()
        self.assertNotIn("mine:plan", rows)

    def test_a_bare_call_that_a_loose_skill_owns_does_not_count_for_mine(self):
        self.third_party_fixture()
        _, rows = self.third_party_rows()
        self.assertEqual(rows["plan"][1:], ["1", "1"])
        used = next(v["html"] for v in self.data()["run"]["visuals"] if v["question"] == "Used Skills")
        self.assertRegex(used, r"<td[^>]*>1</td><td[^>]*>0</td><td[^>]*>plan</td>")
        self.assertNotRegex(used, r"<td[^>]*>2</td><td[^>]*>0</td><td[^>]*>plan</td>")

    def test_a_prefixed_call_still_counts_for_mine(self):
        self.third_party_fixture()
        used = next(v["html"] for v in self.data()["run"]["visuals"] if v["question"] == "Used Skills")
        self.assertRegex(used, r"<td[^>]*>1</td><td[^>]*>0</td><td[^>]*>plan</td>")

    def test_a_bare_call_to_a_third_party_skill_counts_for_it(self):
        self.third_party_fixture()
        self.call("dull", days_ago(1))
        _, rows = self.third_party_rows()
        self.assertEqual(rows["tools:dull"][1:], ["1", "1"])

    def test_dots_follow_recent_and_regular_use(self):
        self.fixture()
        self.plugin("edge", "other-market", ["zero", "old", "light", "often"])
        self.call("edge:old", days_ago(20))
        for _ in range(report.REGULAR_USE - 1):
            self.call("edge:light", days_ago(2 if _ == 0 else 15))
        for _ in range(report.REGULAR_USE):
            self.call("edge:often", days_ago(2 if _ == 0 else 15))
        _, rows = self.third_party_rows()
        self.assertEqual(rows["edge:zero"][0], "🔴")
        self.assertEqual(rows["edge:old"][0], "🟡")
        self.assertEqual(rows["edge:light"][0], "🔵")
        self.assertEqual(rows["edge:often"][0], "🟢")

    def test_the_regular_use_line_is_a_setting_near_the_top_of_the_file(self):
        top = SCRIPT.read_text().splitlines()[:30]
        self.assertTrue(any(line.startswith("REGULAR_USE = ") for line in top))
        self.assertEqual(report.REGULAR_USE, 5)

    def test_third_party_table_has_a_dot_column_first(self):
        self.third_party_fixture()
        html, _ = self.third_party_rows()
        self.assertRegex(html, r"<th[^>]*></th><th[^>]*>Skill</th>")

    def test_no_third_party_skills_gives_no_third_party_section(self):
        self.fixture()
        self.assertNotIn("Third party", [s["name"] for s in self.data()["run"]["sections"]])

    def test_domains_keeps_only_the_named_domains(self):
        self.fixture()
        self.skill("dev", "fix", "2026-03-01")
        r = self.run_tool("--json", "-", "--domains", "scribe,dev")
        self.assertEqual(r.returncode, 0, r.stderr)
        run = json.loads(r.stdout)["run"]
        self.assertEqual([s["name"] for s in run["sections"]], ["dev", "scribe"])
        self.assertIn("0 of 2 skills in the last 7 days", run["answer"])

    def test_domains_drops_the_third_party_section(self):
        self.third_party_fixture()
        r = self.run_tool("--json", "-", "--domains", "engineering")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Third party", [s["name"] for s in json.loads(r.stdout)["run"]["sections"]])

    def test_an_unknown_domain_is_an_error_that_names_it(self):
        self.fixture()
        r = self.run_tool("--json", "-", "--domains", "engineering,enginerring")
        self.assertEqual(r.returncode, 2)
        self.assertIn("enginerring", r.stderr)

    def test_html_with_the_third_party_section_passes_the_report_check(self):
        self.third_party_fixture()
        out = os.path.join(self.dir, "out", "usage.html")
        r = self.run_tool("--html", out, "--writer", str(WRITER))
        self.assertEqual(r.returncode, 0, r.stderr)
        check = subprocess.run(["python3", str(CHECKER), out], capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)


if __name__ == "__main__":
    unittest.main()
