---
name: retire-a-skill
description: >
  Retire a skill from a skills marketplace: move it to `deprecated`, or delete it when it is
  already there. Use when the user says "retire", "deprecate", "kill", or "delete" a skill.
argument-hint: "<skill-name>"
---

# Retire a Skill

The kill switch in the skill lifecycle, companion to `/migrate-a-skill`. A skill retires in two
stages: first **deprecate** (any domain → `deprecated`), then later **delete** (`deprecated` →
gone). This skill picks the right stage automatically from where the skill currently lives.

## Pick what to retire

To see which skills fall out of use, build the use report. `$SKILL_DIR` is this skill's base
directory.

```sh
python3 $SKILL_DIR/scripts/usage_report.py --html .ai/usage_<branch>.html
```

[`scripts/usage_report.py`](scripts/usage_report.py) reads each transcript under
`~/.claude/projects`, subagents included. It writes each skill call to `~/.claude/skill-usage.jsonl`,
so the history outlives the transcript cleanup. The store keeps the last 90 days and drops older calls. The report has pies for the last 7 and 30 days
against the periods before, and for each domain a masthead, the pies, and a folded table of used
skills and one of stale skills. At the bottom, a "Third Party Skills" table lists each installed
skill from another plugin or from `~/.claude/skills`, with its calls in the last 7 and 30 days and a dot: 🔴 none in 30 days, 🟡 none in 7 days, 🔵 used
in 7 days, 🟢 used in 7 days and `REGULAR_USE` calls or more in 30 (set at the top of
`usage_report.py`). A skill that is no longer installed, and each built-in command, is left out. It needs `/write-report`,
and the pies need at least two months of history to compare. [`scripts/usage.py`](scripts/usage.py) prints the same counts as a TSV, one
row for each skill.

A skill with no calls is not always dead. A skill that another skill reads by path leaves no call
in the transcripts. The report leaves out the `persona-` and `principle-` skills for this reason.

## Step 1: Resolve and branch

Parse `<skill-name>`. Find `skills/*/skills/<skill-name>/` under the repo root. The `*` is the
**current domain**.

- Not found → stop, report it.
- Found in more than one domain → ask which one to retire.

Then branch on the current domain:

- **Not `deprecated`** → go to Step 2 (Deprecate).
- **Already `deprecated`** → go to Step 3 (Delete).

**Done when:** you know the skill's location and which branch applies.

## Step 2: Deprecate (move to `deprecated`)

1. **Make it user-invoked.** In the skill's `SKILL.md` frontmatter, set
   `disable-model-invocation: true` and cut the `description` to one human-facing line with no
   trigger list. Keep `argument-hint`. A deprecated skill fires only by hand, so it loads no
   description into context.
2. **Date it.** In the same frontmatter, add `deprecated: <today>`, with today as `YYYY-MM-DD`.
   [`scripts/due.py`](scripts/due.py) reads this date. It lists each deprecated skill that is more
   than 30 days old, with its call count from the usage store. Those are the skills to delete.
3. **Delegate the move.** This is exactly a migration into the `deprecated` domain — don't
   reimplement it. Run `/migrate-a-skill <skill-name> deprecated`, which handles the `git mv`,
   the skill tables in both domains' `README.md`, version bumps, and a single `chore(...)`
   commit. That commit adds the moved directory, so it carries
   the frontmatter edits from items 1 and 2.

**Done when:** the skill lives under `skills/deprecated/skills/` with
`disable-model-invocation: true`, a one-line description, and `deprecated: <today>`, both domains' docs and versions are
updated, and one commit holds the move and the frontmatter edit.

## Step 3: Delete (remove for good)

The skill is in `deprecated` — this is the irreversible stage. Git history is the archive.

1. **Hard confirmation.** Show the user what will be deleted (the directory and its files) and
   require an explicit yes before proceeding. This gate is mandatory — never skip it.
2. **Remove** — `git rm -r skills/deprecated/skills/<skill-name>`.
3. **Prune docs** — remove the skill's row from the skill table in `skills/deprecated/README.md`.
   If it was the last skill in the table, restore the `_None yet._` placeholder under `## Skills`.
4. **Bump version** — minor-bump `skills/deprecated/.claude-plugin/plugin.json`.
5. **Commit** — one commit, then push:

   ```
   chore(deprecated): delete <skill-name>

   <one line: why it's gone — confirmed unused / superseded by X>. History is the archive.
   ```

**Done when:** the directory is gone, the docs no longer mention it, the version is bumped, and
the deletion is committed.
