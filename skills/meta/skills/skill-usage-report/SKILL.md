---
name: skill-usage-report
description: >
  Build an HTML report of skill use from the transcripts: which skills are used, which are stale,
  and which third party skills are installed. Use when the user says "skill usage report" or asks
  which skills fell out of use, or when /retire-a-skill needs a list to pick from.
---

# Skill Usage Report

Show which skills the user calls and which they do not. `$SKILL_DIR` is this skill's base directory.

1. Run `/discover-vault-directory *meta`. `<shared>` is `skill-usage/` in that folder. With no vault on
   the machine, leave out `--shared`, and say that the counts are from this machine only.
2. When `~/.claude/skill-usage.machine` is missing, ask for a one-word name for this machine, such as
   `work` or `home`, and write it to that file. A host name can change with the network.
3. Run the script:

   ```sh
   python3 $SKILL_DIR/scripts/usage_report.py --shared <shared> --html <folder>/usage_<branch>.html
   ```

`<folder>` is the place that the artifact strategy of `/write-to-file` names for a `report`.

[`scripts/usage_report.py`](scripts/usage_report.py) reads each transcript under
`~/.claude/projects`, subagents included. It writes each skill call to `~/.claude/skill-usage.jsonl`,
so the history outlives the transcript cleanup. The store keeps the last 90 days and drops older calls.
With `--shared`, it copies the store to `<shared>/<machine>.jsonl`, with no session ID, and reads the file of each other
machine. The tables then have one count column for each machine, and every other count is the sum. It never writes the file of another machine. The report has pies for the last 7 and 30 days
against the periods before, and for each domain a masthead, the pies, and a folded table of used
skills and one of stale skills. At the bottom, a "Third Party Skills" table lists each installed
skill from another plugin or from `~/.claude/skills`, with its calls in the last 7 and 30 days and a dot: 🔴 none in 30 days, 🟡 none in 7 days, 🔵 used
in 7 days, 🟢 used in 7 days and `REGULAR_USE` calls or more in 30 (set at the top of
`usage_report.py`). A third party skill that is no longer installed, and each built-in command, is left out.
A call counts only for the skill that owns it, by its plugin prefix. A call to a skill or a domain of this
repo that is gone goes to a "Deleted skills" table, and no other count includes it. It needs `/write-report`,
and the pies need at least two months of history to compare. [`../retire-a-skill/scripts/usage.py`](../retire-a-skill/scripts/usage.py) prints the same counts as a TSV, one
row for each skill.

When the user names domains, add `--domains <a>,<b>` and put the domains in the file name, such as
`<folder>/usage_<branch>_dev-meta.html`. The report then shows only those domains and has no third party
table. An unknown domain stops the run and names it.

A skill that another skill reads by path, as `/dev:run` does, leaves no `Skill` call. The script counts
each `Read`, `cat`, `head`, or `sed` of its `SKILL.md` as a use, in a Read column. A read from a session that works in this
repo does not count, because that session edits the skill.

[`scripts/expected_use.json`](scripts/expected_use.json) names the domains that are not judged like the
rest. A `rare` domain, such as the installers, never has a stale table. A `home` domain has none until the
vault holds a file named `home`. Add a domain there when its low use is normal.

To retire a stale skill, run `/retire-a-skill`.

**Done when:** the HTML file exists, and you have named its path.
