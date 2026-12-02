#!/usr/bin/env python3
"""Tests for panel.py. Run: python3 panel.spec.py"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "panel.py")
SKILLS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import panel  # noqa: E402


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

    def test_a_missing_argument_prints_the_usage(self):
        for args in (["files.txt"], ["files.txt", "diff.patch", "--repo"]):
            with self.subTest(args=args):
                r = subprocess.run(["python3", SCRIPT, *args], capture_output=True, text=True)
                self.assertEqual(r.returncode, 2)
                self.assertIn("usage:", r.stderr)


def persona(keys):
    lines = ["---", "name: persona-x", "description: A lane.", "disable-model-invocation: true"]
    for key, value in keys.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            lines += [f"  - '{item}'" for item in value]
        else:
            lines.append(f"{key}: {value}")
    return "\n".join(lines + ["---", "", "Body.", ""])


class Lanes(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.dir, "skills", "mob-review", "scripts"))
        self.script = os.path.join(self.dir, "skills", "mob-review", "scripts", "panel.py")
        shutil.copy(SCRIPT, self.script)

    def lane(self, name, **keys):
        folder = os.path.join(self.dir, "skills", f"persona-{name}")
        os.makedirs(folder)
        with open(os.path.join(folder, "SKILL.md"), "w") as f:
            f.write(persona({k.replace("_", "-"): v for k, v in keys.items()}))

    def panel(self, files, *diffs, repo=None):
        patch = os.path.join(self.dir, "diff.patch")
        listing = os.path.join(self.dir, "files.txt")
        with open(patch, "w") as f:
            f.write("".join(diffs))
        with open(listing, "w") as f:
            f.write("".join(p + "\n" for p in files))
        args = ["--repo", repo] if repo else []
        r = subprocess.run(["python3", self.script, listing, patch, *args], capture_output=True, text=True,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        return [line for line in r.stdout.splitlines() if not line.startswith("size:")]

    def test_an_include_glob_launches_the_lane(self):
        self.lane("ui", guard_files=["*.vue"])
        self.assertEqual(self.panel(["src/a/b.vue"]), ["launch ui mechanical reviewer"])

    def test_a_double_star_glob_matches_any_depth(self):
        self.lane("e2e", guard_files=["apps/**/*.ts"])
        self.assertEqual(self.panel(["apps/x.ts"]), ["launch e2e mechanical reviewer"])
        self.assertEqual(self.panel(["apps/a/b/c.ts"]), ["launch e2e mechanical reviewer"])

    def test_a_glob_matches_a_tail_of_the_path(self):
        self.lane("tests", guard_files=["tests/**"])
        self.assertEqual(self.panel(["apps/web/tests/a.ts"]), ["launch tests mechanical reviewer"])

    def test_a_single_star_does_not_cross_a_folder(self):
        self.lane("hooks", guard_files=["use*.ts"])
        self.assertEqual(self.panel(["src/users/list.ts"]), ["skip hooks no file matches"])

    def test_a_bang_glob_excludes_a_test_file(self):
        self.lane("code", guard_files=["*.ts", "!*.spec.*"])
        self.assertEqual(self.panel(["src/a.spec.ts"]), ["skip code no file matches"])
        self.assertEqual(self.panel(["src/a.spec.ts", "src/a.ts"]), ["launch code mechanical reviewer"])

    def test_no_matching_file_skips_the_lane(self):
        self.lane("ui", guard_files=["*.vue"])
        self.assertEqual(self.panel(["README.md"]), ["skip ui no file matches"])

    def test_judge_hunks_matches_an_added_line(self):
        self.lane("errors", guard_files=["*.ts"], judge_hunks=["\\bcatch\\b"])
        diff = file_diff("src/a.ts", added=1).replace("+new", "+} catch (e) {")
        self.assertEqual(self.panel(["src/a.ts"], diff), ["judge errors mechanical reviewer \\bcatch\\b"])

    def test_judge_hunks_matches_a_removed_line(self):
        self.lane("errors", guard_files=["*.ts"], judge_hunks=["catch"])
        diff = file_diff("src/a.ts", removed=1).replace("-old", "-} catch (e) {")
        self.assertEqual(self.panel(["src/a.ts"], diff), ["judge errors mechanical reviewer catch"])

    def test_judge_hunks_ignores_a_context_line(self):
        self.lane("errors", guard_files=["*.ts"], judge_hunks=["catch"])
        diff = file_diff("src/a.ts", added=1, context=1).replace(" same", " } catch (e) {")
        self.assertEqual(self.panel(["src/a.ts"], diff), ["skip errors no changed line matches"])

    def test_judge_hunks_ignores_a_file_outside_the_guard(self):
        self.lane("errors", guard_files=["*.ts", "!*.spec.*"], judge_hunks=["catch"])
        diff = file_diff("src/a.spec.ts", added=1).replace("+new", "+catch")
        self.assertEqual(self.panel(["src/a.spec.ts", "src/b.ts"], diff, file_diff("src/b.ts", added=1)),
                         ["skip errors no changed line matches"])

    def test_judge_hunks_reads_a_quote_doubled_by_yaml(self):
        self.lane("copy", guard_files=["*.ts"], judge_hunks=["[''\"]Save"])
        diff = file_diff("src/a.ts", added=1).replace("+new", "+label: 'Save'")
        self.assertEqual(self.panel(["src/a.ts"], diff), ["judge copy mechanical reviewer ['\"]Save"])

    def test_panel_model_prints_its_role(self):
        self.lane("security", guard_files=["*.ts"], panel_model="reviewer")
        self.assertEqual(self.panel(["src/a.ts"]), ["launch security reviewer"])

    def test_a_lane_with_no_panel_model_is_a_mechanical_reviewer(self):
        self.lane("naming", guard_files=["*.ts"])
        self.assertEqual(self.panel(["src/a.ts"]), ["launch naming mechanical reviewer"])

    def test_a_lane_with_no_guard_files_is_a_judge_lane_on_any_diff(self):
        self.lane("ac-check", panel_model="reviewer")
        self.assertEqual(self.panel(["README.md"]), ["judge ac-check reviewer no file guard"])

    def test_a_lane_with_only_judge_hunks_greps_every_changed_file(self):
        self.lane("e2e", judge_hunks=["playwright"])
        diff = file_diff("x/a.ts", added=1).replace("+new", "+import { test } from '@playwright/test'")
        self.assertEqual(self.panel(["x/a.ts"], diff), ["judge e2e mechanical reviewer playwright"])
        self.assertEqual(self.panel(["x/a.ts"], file_diff("x/a.ts", added=1)), ["skip e2e no changed line matches"])

    def test_lanes_print_in_name_order_before_the_size_line(self):
        self.lane("b", guard_files=["*.ts"])
        self.lane("a", guard_files=["*.vue"])
        self.assertEqual(self.panel(["src/a.ts"]), ["skip a no file matches", "launch b mechanical reviewer"])

    def addendum(self, name, text):
        repo = os.path.join(self.dir, "repo")
        folder = os.path.join(repo, "docs", "agents", "personas")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name), "w") as f:
            f.write(text)
        return repo, os.path.join(folder, name)

    def test_an_addendum_joins_the_launch_line_of_its_lane(self):
        self.lane("ui", guard_files=["*.vue"])
        repo, path = self.addendum("ui.md", "---\nextends: ui\n---\n\nRules.\n")
        self.assertEqual(self.panel(["src/a.vue"], repo=repo), [f"launch ui mechanical reviewer addendum {path}"])

    def test_an_addendum_joins_the_judge_line_of_its_lane(self):
        self.lane("ac-check", panel_model="reviewer")
        repo, path = self.addendum("ac-check.md", "---\nextends: ac-check\n---\n")
        self.assertEqual(self.panel(["README.md"], repo=repo),
                         [f"judge ac-check reviewer no file guard addendum {path}"])

    def test_the_extends_key_names_the_lane_and_not_the_file_name(self):
        self.lane("ui", guard_files=["*.vue"])
        repo, path = self.addendum("house-copy.md", "---\nextends: ui\n---\n")
        self.assertEqual(self.panel(["src/a.vue"], repo=repo), [f"launch ui mechanical reviewer addendum {path}"])

    def test_an_addendum_for_a_skipped_lane_adds_no_line(self):
        self.lane("ui", guard_files=["*.vue"])
        repo, _ = self.addendum("ui.md", "---\nextends: ui\n---\n")
        self.assertEqual(self.panel(["README.md"], repo=repo), ["skip ui no file matches"])

    def test_an_addendum_for_an_unknown_lane_gives_a_warning_and_no_launch(self):
        self.lane("ui", guard_files=["*.vue"])
        repo, path = self.addendum("nope.md", "---\nextends: nope\n---\n")
        self.assertEqual(self.panel(["src/a.vue"], repo=repo),
                         ["launch ui mechanical reviewer", f"warn addendum {path} extends unknown lane nope"])

    def test_an_addendum_with_no_extends_key_gives_a_warning(self):
        self.lane("ui", guard_files=["*.vue"])
        repo, path = self.addendum("ui.md", "Rules with no frontmatter.\n")
        self.assertEqual(self.panel(["src/a.vue"], repo=repo),
                         ["launch ui mechanical reviewer", f"warn addendum {path} has no extends key"])

    def test_a_repo_with_no_addenda_folder_changes_no_line(self):
        self.lane("ui", guard_files=["*.vue"])
        self.assertEqual(self.panel(["src/a.vue"], repo=self.dir), ["launch ui mechanical reviewer"])


ROLES = {"reviewer", "mechanical reviewer"}
REVIEWER_LANES = {"security", "production-protector", "structure", "skills", "api-integrity",
                  "tests", "correctness"}
MERGED = {
    "readability": ["comments", "naming", "typing"],
    "structure": ["code-quality", "architecture", "best-practice"],
    "failure-paths": ["error-handling", "async-state", "resilience"],
    "tests": ["test-design", "test-quality", "vitest"],
    "ui": ["a11y", "design-system", "i18n"],
    "ui-input": ["form-behaviour", "text-input", "value-display", "url-state", "file-upload"],
    "performance": ["vue-reactivity", "tanstack", "bundle-size"],
    "integration-test": ["integration-test", "browser-e2e"],
}
REPO = os.path.dirname(os.path.dirname(os.path.dirname(SKILLS)))
PERSONA_NAME = re.compile(r"(?<![<\w-])persona-([a-z0-9]+(?:-[a-z0-9]+)*)")
NOT_LANES = {"name", "rule"}


class RealRepo(unittest.TestCase):
    def personas(self):
        for name in sorted(os.listdir(SKILLS)):
            path = os.path.join(SKILLS, name, "SKILL.md")
            if name.startswith("persona-") and os.path.isfile(path):
                with open(path) as f:
                    yield name[len("persona-"):], panel.frontmatter(f.read())

    def test_every_persona_frontmatter_parses(self):
        for lane, keys in self.personas():
            with self.subTest(lane=lane):
                self.assertEqual(keys.get("name"), f"persona-{lane}")
                self.assertIn(keys.get("panel-model"), ROLES)
                for key in ("guard-files", "judge-hunks"):
                    self.assertIsInstance(keys.get(key, []), list)
                    self.assertTrue(all(keys.get(key, [])))
                    self.assertFalse([item for item in keys.get(key, []) if item[:1] in "'\""])
                self.assertTrue(any(not g.startswith("!") for g in keys.get("guard-files", ["x"])))
                for pattern in keys.get("judge-hunks", []):
                    re.compile(pattern)

    def test_the_reviewer_lanes_keep_the_reviewer_role(self):
        roles = {lane: keys.get("panel-model") for lane, keys in self.personas()}
        self.assertEqual({lane for lane, role in roles.items() if role == "reviewer"},
                         REVIEWER_LANES & roles.keys())

    def test_every_persona_skill_md_is_at_or_under_10_kb(self):
        for lane, _ in self.personas():
            with self.subTest(lane=lane):
                self.assertLessEqual(os.path.getsize(os.path.join(SKILLS, f"persona-{lane}", "SKILL.md")), 10240)

    def test_the_panel_has_twenty_lanes(self):
        self.assertEqual(len(list(self.personas())), 20)

    def test_panel_md_holds_no_guard_and_no_model_list(self):
        with open(os.path.join(SKILLS, "mob-review", "PANEL.md")) as f:
            text = f.read()
        self.assertFalse("Guard" in text, "PANEL.md names a guard")
        self.assertFalse("## Model" in text, "PANEL.md has a Model list")

    def test_the_real_panel_prints_one_line_for_each_lane(self):
        names = [lane for lane, _ in self.personas()]
        with tempfile.TemporaryDirectory() as d:
            listing, patch = os.path.join(d, "files.txt"), os.path.join(d, "diff.patch")
            with open(listing, "w") as f:
                f.write("src/a.ts\n")
            with open(patch, "w") as f:
                f.write(file_diff("src/a.ts", added=1))
            r = subprocess.run(["python3", SCRIPT, listing, patch], capture_output=True, text=True,
                               env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        lanes = [line.split()[1] for line in r.stdout.splitlines() if not line.startswith("size:")]
        self.assertEqual(lanes, names)

    def test_every_persona_that_a_markdown_file_names_exists(self):
        for root, dirs, files in os.walk(REPO):
            dirs[:] = [d for d in dirs if d not in (".git", ".ai")]
            for name in files:
                if not name.endswith(".md"):
                    continue
                path = os.path.join(root, name)
                with open(path) as f:
                    lanes = set(PERSONA_NAME.findall(f.read())) - NOT_LANES
                for lane in lanes:
                    with self.subTest(file=os.path.relpath(path, REPO), lane=lane):
                        self.assertTrue(os.path.isdir(os.path.join(SKILLS, f"persona-{lane}")))

    def real_panel(self, path, *added):
        with tempfile.TemporaryDirectory() as d:
            listing, patch = os.path.join(d, "files.txt"), os.path.join(d, "diff.patch")
            with open(listing, "w") as f:
                f.write(path + "\n")
            with open(patch, "w") as f:
                f.write(file_diff(path).replace("@@ -1,0 +1,0 @@", f"@@ -0,0 +1,{len(added)} @@")
                        + "".join(f"+{line}\n" for line in added))
            r = subprocess.run(["python3", SCRIPT, listing, patch], capture_output=True, text=True,
                               env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        return {line.split()[1]: line for line in r.stdout.splitlines() if not line.startswith("size:")}

    def assertReaches(self, lane, path, *added):
        line = self.real_panel(path, *added)[lane]
        self.assertRegex(line, r"^(launch|judge) ", f"{path}: {line}")

    def test_a_js_catch_reaches_failure_paths(self):
        self.assertReaches("failure-paths", "src/stores/cart.js", "  .catch(() => {})")

    def test_a_company_switch_line_reaches_failure_paths(self):
        self.assertReaches("failure-paths", "apps/web/src/stores/cart.ts",
                           "bus.on('company-switched', () => { items.value = [] })")

    def test_source_in_a_language_off_the_old_list_reaches_the_any_language_lanes(self):
        for path in ("lib/cart.dart", "lib/cart.ex", "db/migrate.sql", "bin/release", ".githooks/pre-push"):
            for lane in ("structure", "tests", "correctness"):
                with self.subTest(path=path, lane=lane):
                    self.assertReaches(lane, path, "total = price * qty")

    def test_a_tests_file_reaches_tests(self):
        self.assertReaches("tests", "Tests/CartTests.vb", "Assert.AreEqual(2, total)")

    def test_a_class_string_in_a_jsx_or_less_file_reaches_ui(self):
        self.assertReaches("ui", "src/components/Cart.jsx", '<div className="flex gap-2">')
        self.assertReaches("ui", "src/styles/main.less", "  color: var(--brand);")

    def test_a_nested_api_field_read_reaches_ui_input(self):
        self.assertReaches("ui-input", "apps/web/src/order.ts", "  const name = order.product.name")

    def test_a_query_in_a_js_file_outside_apps_reaches_performance(self):
        self.assertReaches("performance", "src/api/orders.js", "export const useOrders = () => useQuery(opts)")

    def test_a_posthog_call_in_a_js_file_reaches_analytics(self):
        self.assertReaches("analytics", "src/checkout.js", "posthog.capture('order_placed')")

    def test_a_non_ascii_file_name_reaches_ui_and_correctness(self):
        for lane in ("ui", "correctness"):
            with self.subTest(lane=lane):
                self.assertReaches(lane, "src/Café.vue", "<p>{{ total }}</p>")

    def test_every_git_diff_that_writes_a_scratch_file_keeps_non_ascii_paths(self):
        writes = []
        for name in ("SKILL.md", "BRIEF-EXTRAS.md"):
            with open(os.path.join(SKILLS, "mob-review", name)) as f:
                writes += re.findall(r"git\b[^`\n]*?\bdiff\b[^`\n]*?> \"\$SCRATCH/[^`\n]*", f.read())
        self.assertEqual(len(writes), 4)
        for line in writes:
            with self.subTest(line=line):
                self.assertTrue(line.startswith("git -c core.quotePath=false diff "))

    def test_each_old_lane_is_a_section_or_a_reference_file_of_its_new_lane(self):
        for lane, olds in MERGED.items():
            folder = os.path.join(SKILLS, f"persona-{lane}")
            with open(os.path.join(folder, "SKILL.md")) as f:
                headings = {line.lstrip("#").strip() for line in f if line.startswith("#")}
            for old in olds:
                with self.subTest(lane=lane, old=old):
                    if old != lane:
                        self.assertFalse(os.path.exists(os.path.join(SKILLS, f"persona-{old}")))
                    self.assertTrue(old in headings or os.path.isfile(os.path.join(folder, "references", f"{old}.md")))


if __name__ == "__main__":
    unittest.main()
