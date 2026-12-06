---
name: update-plan
description: >
  Update an existing plan document in place with the current state of progress, so a fresh
  agent can cold-start from it. Takes one argument: the @-tagged file path to update. Use when
  the user says "update plan" or "update the plan".
argument-hint: "@path/to/plan.md"
---

Update the plan with the current state of progress, for the purpose of bootstrapping a
fresh agent for a cold start.

## Home

A plan reference is an @-tagged file path, or a ticket that `/look-up` reads. Every skill that
reads or writes a plan passes the reference on and does not care where the plan lives. Only this
skill knows. The home of a plan is the place that the reference names.

- **File home:** edit the file in place.
- **Ticket home:** the plan is the Plan section of the ticket, with its YAML header first in a
  fenced `yaml` block. Read it with `/look-up`. Keep a working copy as a plan file in the folder
  that `/write-to-file` uses for doctype `plan`, named `plan_<KEY>.md`. Run each edit and each
  check on the working copy. After each edit, write the working copy back to the Plan section with
  the tracker's edit command, and change no other section of the ticket. When the working copy and
  the ticket differ at the start, the ticket wins.

The rest of this skill says "the file" for the working copy.

- Edit the file in place. Preserve its existing structure and headings — fold progress into the
  document it already is, don't replace it with a fresh plan.
- Mark what's done, what's in progress, and what's next. Update stale claims to match reality.
- Don't duplicate content already captured in other artifacts (PRDs, ADRs, issues, commits,
  diffs) — reference them by path or URL.
- Redact anything sensitive (keys, passwords, PII).

If the file is a plan, run `python3 $SKILL_DIR/../write-to-file/scripts/check_plan.py <absolute plan path>`. `$SKILL_DIR` is this
skill's base directory. Run it after the edit. A plan has `doctype: plan` in its YAML header, or a name that starts
with `plan_` or `handoff_`. On exit 1, stop, and give each error line. For a file with no YAML header, say that
`/write-to-file` can migrate it to the plan layout.

When the caller gives choices that the agent made with no user, record each one. Run
`python3 $SKILL_DIR/scripts/log_decision.py <absolute plan path> --decision=<text> --reason=<text> --evidence=<text> --result=<text>`
once for each choice. Write each flag as `--field=value`, so that a value that starts with a dash is not read as a flag. The script writes `decisions_<KEY>.tsv` beside the plan. On the first call, the script adds `- Decision log: decisions_<KEY>.tsv` to `Progress`, so do not add it. A choice whose result is not known yet gets `--result=open: <what settles it>`. When the result is known, run
`python3 $SKILL_DIR/scripts/log_decision.py result <absolute plan path> <row> --result=<text>`. `<row>` is the number of the row in the log, counted from 1, with the header not counted. `/sitrep` prints this number for each open row. Log each choice that the caller gives, even when the plan already records it. Skip only a choice
that the log already holds.

The reader is a cold agent with none of this conversation's context. Write so it can pick up
and continue without asking.

Write every line you add or rewrite in **Simplified Technical English**. Read
[`STE.md`](../../STE.md) before you write, and follow every rule in it. Leave untouched lines alone — this is a progress update, not a rewrite.
