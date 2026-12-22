#!/usr/bin/env python3
"""Run: python3 install_agents_md.spec.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "install_agents_md.py")
REAL_FILES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "files")
REAL_SECTIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sections")

ALPHA = "Alpha rule.\n"
BETA = "## Beta heading\n\nTool is {{beta_tool}}.\n"
SECTIONS = {
    "alpha.md": "lists: Alpha old\n\n" + ALPHA,
    "beta.md": "replaces: ## Beta heading\n\n" + BETA,
}
VALUES = {"beta_tool": "hammer"}

ALPHA_BLOCK = "<!-- managed: alpha -->\nAlpha rule.\n<!-- end managed -->\n"
BETA_BLOCK = "<!-- managed: beta -->\n## Beta heading\n\nTool is hammer.\n<!-- end managed -->\n"
BLOCKS = ALPHA_BLOCK + "\n" + BETA_BLOCK


class Env:
    def __init__(self, tc, sections=None, values=VALUES):
        self.dir = tempfile.mkdtemp()
        tc.addCleanup(lambda: __import__("shutil").rmtree(self.dir, ignore_errors=True))
        self.sections = os.path.join(self.dir, "sections")
        os.makedirs(self.sections)
        for name, text in (sections or SECTIONS).items():
            with open(os.path.join(self.sections, name), "w") as f:
                f.write(text)
        self.files = os.path.join(self.dir, "files")
        os.makedirs(self.files)
        self.target = os.path.join(self.dir, "claude", "AGENTS.md")
        os.makedirs(os.path.dirname(self.target))
        self.tools = os.path.join(self.dir, "claude", "tools")
        self.bak = self.target + ".bak"
        self.values = os.path.join(self.dir, "values.json")
        if values is not None:
            with open(self.values, "w") as f:
                json.dump(values, f)

    def write(self, text):
        with open(self.target, "wb") as f:
            f.write(text.encode())

    def read(self):
        with open(self.target, "rb") as f:
            return f.read().decode()

    def run(self, *extra):
        p = subprocess.run(
            [sys.executable, SCRIPT, "--target", self.target, "--values", self.values,
             "--sections", self.sections, "--files", self.files, *extra],
            capture_output=True, text=True,
        )
        return p.returncode, p.stdout, p.stderr


class FirstRun(unittest.TestCase):
    def test_blocks_go_at_the_top_and_user_text_stays_byte_for_byte(self):
        e = Env(self)
        old = "# Mine\r\n\nline  with trailing space \n\n\nend"
        e.write(old)
        code, _, err = e.run()
        self.assertEqual(code, 0, err)
        self.assertEqual(e.read(), BLOCKS + "\n" + old)

    def test_backup_holds_the_old_bytes(self):
        e = Env(self)
        e.write("old text\n")
        e.run()
        with open(e.bak) as f:
            self.assertEqual(f.read(), "old text\n")

    def test_missing_target_is_created_with_the_blocks_and_no_backup(self):
        e = Env(self)
        code, _, err = e.run()
        self.assertEqual(code, 0, err)
        self.assertEqual(e.read(), BLOCKS)
        self.assertFalse(os.path.exists(e.bak))


class SecondRun(unittest.TestCase):
    def test_second_run_gives_the_same_bytes_and_keeps_the_first_backup(self):
        e = Env(self)
        e.write("# Mine\n\ntext\n")
        e.run()
        first = e.read()
        code, out, err = e.run()
        self.assertEqual(code, 0, err)
        self.assertEqual(e.read(), first)
        with open(e.bak) as f:
            self.assertEqual(f.read(), "# Mine\n\ntext\n")

    def test_old_markers_replace_only_the_inside_and_text_around_stays(self):
        e = Env(self)
        stale = (
            "before\n\n<!-- managed: alpha -->\nstale alpha\n<!-- end managed -->\n"
            "\nbetween\n\n<!-- managed: beta -->\nstale beta\n<!-- end managed -->\n\nafter\n"
        )
        e.write(stale)
        code, _, err = e.run()
        self.assertEqual(code, 0, err)
        self.assertEqual(
            e.read(),
            "before\n\n" + ALPHA_BLOCK + "\nbetween\n\n" + BETA_BLOCK + "\nafter\n",
        )
        with open(e.bak) as f:
            self.assertEqual(f.read(), stale)

    def test_a_block_missing_from_the_file_goes_to_the_top(self):
        e = Env(self)
        e.write("<!-- managed: beta -->\nstale\n<!-- end managed -->\nmine\n")
        e.run()
        self.assertEqual(e.read(), ALPHA_BLOCK + "\n" + BETA_BLOCK + "mine\n")


class ToolFiles(unittest.TestCase):
    def put(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def get(self, path):
        with open(path) as f:
            return f.read()

    def test_each_file_goes_to_the_tools_folder_beside_the_target(self):
        e = Env(self)
        self.put(os.path.join(e.files, "models.md"), "new\n")
        code, out, err = e.run()
        self.assertEqual(code, 0, err)
        self.assertEqual(self.get(os.path.join(e.tools, "models.md")), "new\n")
        self.assertIn("tools/models.md: created", out)

    def test_a_changed_file_gets_a_backup_and_other_files_stay(self):
        e = Env(self)
        self.put(os.path.join(e.files, "models.md"), "new\n")
        self.put(os.path.join(e.tools, "models.md"), "old\n")
        self.put(os.path.join(e.tools, "browser.md"), "mine\n")
        _, out, _ = e.run()
        self.assertIn("tools/models.md: updated", out)
        self.assertEqual(self.get(os.path.join(e.tools, "models.md.bak")), "old\n")
        self.assertEqual(self.get(os.path.join(e.tools, "browser.md")), "mine\n")

    def test_a_second_run_says_unchanged_and_keeps_the_first_backup(self):
        e = Env(self)
        self.put(os.path.join(e.files, "models.md"), "new\n")
        self.put(os.path.join(e.tools, "models.md"), "old\n")
        e.run()
        _, out, _ = e.run()
        self.assertEqual(out, "unchanged\ntools/models.md: unchanged\n")
        self.assertEqual(self.get(os.path.join(e.tools, "models.md.bak")), "old\n")

    def test_a_bad_marker_writes_no_tool_file(self):
        e = Env(self)
        self.put(os.path.join(e.files, "models.md"), "new\n")
        e.write("<!-- managed: alpha -->\nno end\n")
        self.assertEqual(e.run()[0], 1)
        self.assertFalse(os.path.exists(e.tools))


class Hydration(unittest.TestCase):
    def test_missing_value_renders_none_and_warns_with_the_key(self):
        e = Env(self, values={})
        e.write("mine\n")
        code, _, err = e.run()
        self.assertEqual(code, 0)
        self.assertIn("beta_tool", err)
        self.assertIn("HYDRATE.md", err)
        self.assertIn("Tool is none.", e.read())
        self.assertTrue(e.read().endswith("mine\n"))

    def test_missing_values_file_counts_as_no_values(self):
        e = Env(self, values=None)
        e.write("mine\n")
        code, _, err = e.run()
        self.assertEqual(code, 0)
        self.assertIn("beta_tool", err)
        self.assertIn("Tool is none.", e.read())


class BadMarkers(unittest.TestCase):
    def check(self, text):
        e = Env(self)
        e.write(text)
        code, _, err = e.run()
        self.assertEqual(code, 1)
        self.assertTrue(err)
        self.assertEqual(e.read(), text)
        self.assertFalse(os.path.exists(e.bak))

    def test_unmatched_start_marker(self):
        self.check("<!-- managed: alpha -->\nno end\n")

    def test_unknown_block_name(self):
        self.check("<!-- managed: gamma -->\nx\n<!-- end managed -->\n")

    def test_start_marker_inside_an_open_block(self):
        self.check("<!-- managed: alpha -->\n<!-- managed: beta -->\nx\n<!-- end managed -->\n")

    def test_end_marker_with_no_start(self):
        self.check("x\n<!-- end managed -->\n")


class OldSections(unittest.TestCase):
    OLD = "# Top\n\n## Beta heading\n\nold beta text\n\n### Sub\n\nsub text\n\n## Next\n\nnext text\n"

    def test_old_heading_is_listed_and_kept_without_the_flag(self):
        e = Env(self)
        e.write(self.OLD)
        code, out, err = e.run()
        self.assertEqual(code, 0, err)
        self.assertIn("OLD beta", out)
        self.assertIn("## Beta heading", out)
        self.assertTrue(e.read().endswith("\n" + self.OLD))

    def test_block_heading_inside_markers_is_not_listed(self):
        e = Env(self)
        e.write("mine\n")
        e.run()
        _, out, _ = e.run()
        self.assertNotIn("OLD", out)

    def test_drop_deletes_the_section_up_to_the_next_heading_of_the_same_level(self):
        e = Env(self)
        e.write(self.OLD)
        code, _, err = e.run("--drop", "beta")
        self.assertEqual(code, 0, err)
        self.assertEqual(e.read(), BLOCKS + "\n# Top\n\n## Next\n\nnext text\n")

    def test_drop_at_end_of_file_deletes_to_the_end(self):
        e = Env(self)
        e.write("# Top\n\n## Beta heading\n\ntail\n")
        e.run("--drop", "beta")
        self.assertEqual(e.read(), BLOCKS + "\n# Top\n\n")

    def test_drop_stops_at_a_higher_level_heading(self):
        e = Env(self)
        e.write("## Beta heading\n\nx\n\n# Higher\n\ny\n")
        e.run("--drop", "beta")
        self.assertEqual(e.read(), BLOCKS + "\n# Higher\n\ny\n")

    def test_drop_works_on_a_file_that_already_has_the_blocks(self):
        e = Env(self)
        e.write(self.OLD)
        e.run()
        code, _, err = e.run("--drop", "beta")
        self.assertEqual(code, 0, err)
        self.assertEqual(e.read(), BLOCKS + "\n# Top\n\n## Next\n\nnext text\n")

    def test_drop_of_an_unknown_name_exits_1_and_writes_nothing(self):
        e = Env(self)
        e.write(self.OLD)
        code, _, err = e.run("--drop", "nope")
        self.assertEqual(code, 1)
        self.assertIn("nope", err)
        self.assertEqual(e.read(), self.OLD)

    def test_old_heading_line_number_counts_the_original_file_past_a_block(self):
        e = Env(self)
        e.write("<!-- managed: alpha -->\nx\n<!-- end managed -->\nmine\n## Beta heading\nold\n")
        _, out, _ = e.run()
        self.assertIn("OLD beta: line 5:", out)

    def test_listed_line_number_ignores_lines_that_a_drop_removes(self):
        e = Env(self)
        e.write("## Beta heading\nold\nmore\n# Next\nAlpha old rule\n")
        _, out, _ = e.run("--drop", "beta")
        self.assertIn("EDIT alpha: line 5:", out)

    def test_drop_removes_every_copy_of_the_heading(self):
        e = Env(self)
        e.write("## Beta heading\na\n# Mid\n## Beta heading\nb\n")
        e.run("--drop", "beta")
        self.assertEqual(e.read(), BLOCKS + "\n# Mid\n")

    def test_drop_with_no_old_heading_says_so_and_exits_0(self):
        e = Env(self)
        e.write("mine\n")
        code, out, _ = e.run("--drop", "beta")
        self.assertEqual(code, 0)
        self.assertIn("NOT FOUND beta", out)

    def test_hash_line_inside_a_fence_does_not_end_the_section(self):
        e = Env(self)
        e.write("## Beta heading\n```\n# not a heading\n```\nstill old\n# Next\n")
        e.run("--drop", "beta")
        self.assertEqual(e.read(), BLOCKS + "\n# Next\n")

    def test_listed_lines_are_shown_and_never_changed(self):
        e = Env(self)
        e.write("Alpha old rule\nkeep\n")
        code, out, _ = e.run()
        self.assertEqual(code, 0)
        self.assertIn("EDIT alpha", out)
        self.assertIn("Alpha old rule", out)
        self.assertTrue(e.read().endswith("\nAlpha old rule\nkeep\n"))


class BadValues(unittest.TestCase):
    def test_malformed_values_file_exits_1_with_no_write(self):
        e = Env(self)
        with open(e.values, "w") as f:
            f.write("{nope")
        e.write("mine\n")
        code, _, err = e.run()
        self.assertEqual(code, 1)
        self.assertIn("not valid JSON", err)
        self.assertEqual(e.read(), "mine\n")


class ShippedSections(unittest.TestCase):
    def test_shipped_sections_install_twice_with_the_keys_they_name(self):
        import re
        keys = set()
        names = []
        for name in sorted(os.listdir(REAL_SECTIONS)):
            names.append(name[:-3])
            with open(os.path.join(REAL_SECTIONS, name)) as f:
                keys |= set(re.findall(r"\{\{(\w+)\}\}", f.read()))
        self.assertEqual(names, ["coding", "models", "tools"])
        e = Env(self, sections={}, values={k: "v" for k in keys})
        e.sections = REAL_SECTIONS
        e.write("mine\n")
        self.assertEqual(e.run()[0], 0)
        first = e.read()
        self.assertNotIn("{{", first)
        self.assertTrue(first.endswith("\nmine\n"))
        e.run()
        self.assertEqual(e.read(), first)

    def test_tools_block_has_a_worktree_row(self):
        e = Env(self, sections={}, values={"worktree_tool": "hammer"})
        e.sections = REAL_SECTIONS
        e.run()
        self.assertIn("| Worktree | hammer | none |", e.read())

    def test_coding_block_holds_the_comments_rule(self):
        e = Env(self, sections={}, values={})
        e.sections = REAL_SECTIONS
        e.run()
        self.assertIn(
            "No comments. Two exceptions: tool directives and comments that lint requires.",
            e.read(),
        )

    def test_the_models_file_holds_the_effort_ladder_and_the_block_points_to_it(self):
        e = Env(self, sections={}, values={})
        e.sections, e.files = REAL_SECTIONS, REAL_FILES
        e.run()
        self.assertIn("~/.claude/tools/models.md", e.read())
        self.assertNotIn("| Role ", e.read().split("## Tools")[0])
        with open(os.path.join(e.tools, "models.md")) as f:
            text = " ".join(f.read().split())
        self.assertNotIn("persona", text)
        self.assertIn("`low`, `medium`, `high`, `xhigh`, `max`", text)
        self.assertIn("write the premise down and test it", text)
        self.assertIn("the next step is `opus` at `max`", text)
        self.assertIn("The ceiling is `opus` at `max`", text)


if __name__ == "__main__":
    unittest.main()
