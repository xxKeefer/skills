---
name: write-to-file
description: >
  Write a map, spec, plan, findings, report, or scratch file to the place that the artifact
  strategy names for its doctype: local, github, vault, or project. Use whenever a skill or workflow makes
  a document to `@`-reference later, or needs to find where one is.
---

Write the given content to the place that the artifact strategy names for its doctype.

## Doctypes

| Doctype | Holds | Template |
|---|---|---|
| `map` | the order of many units, shared decisions, a tick per unit | [`templates/map.md`](templates/map.md) |
| `spec` | what to build for one change, and why | [`templates/spec.md`](templates/spec.md) |
| `plan` | goal, steps, progress, pending decisions, follow-ups | [`templates/plan.md`](templates/plan.md) |
| `findings` | a question, its answer, the evidence, open points | [`templates/findings.md`](templates/findings.md) |
| `report` | a review or audit result, HTML with a JSON `runs` block and rows to tick. `/write-report` writes it, and runs its own check | none |
| `scratch` | anything | none |

Refuse any other doctype. Write no file, and reply with the six doctypes above. When the caller
names no doctype, use `scratch`.

A file with a template has the template's layout. After you write a `plan`, run
`python3 scripts/check_plan.py <absolute plan path>` from this skill's folder. After you write a
`spec`, run `python3 scripts/check_spec.py <absolute spec path>` from this skill's folder. After you write a
`findings` file, run `python3 scripts/check_findings.py <absolute findings path>` from this skill's folder. On exit
1, fix each line that it names, and run it again. Give the last line of the check, the open count
(`open points: <n>` for a findings file), to the caller.

## Behaviour

1. Check the doctype against the set above.
2. Find the artifact strategy, and the place that it names for this doctype. See
   [Artifact strategy](#artifact-strategy).
3. For a folder, make sure that it exists, and write the file to `{folder}/{filename}`. For an
   issue or a tracker, write a temporary copy, and run step 4 on it before you publish it.
4. For a `plan`, a `spec`, or a `findings` file, run its check
5. Report the written path so the user can load it with `@{path}`. For an issue or a tracker, report
   its URL.

**Done when:** the content is at the place that the strategy names, you reported its path or URL,
and a `plan`, a `spec`, or a `findings` file passes its check. For a doctype outside the set, you
wrote no file and named the set.

## Artifact strategy

The strategy names the place for each doctype. Use the first one that you find:

1. The `### Artifacts` block under `## Agent skills` in the repo's `CLAUDE.md` or `AGENTS.md`.
2. The user's instructions, such as an output folder that they name for this kind of repo.
3. Else `local`.

| Strategy | Place |
|---|---|
| `local` | `~/studio/.ai/<project>/<unit>/{filename}`. The path is the same on each machine. |
| `github` | A `spec` is the `## Spec` section of the GitHub issue for the work. A `plan` is its `## Plan` section. Never change the `## Description` section, which a human writes. Each other doctype goes to the `local` place. |
| `vault` | `<projects dir>/<project>/artifacts/<unit>/{filename}` in the Obsidian vault. Find `<projects dir>` with `/discover-vault-directory`, glob `*projects`. The vault syncs between machines. |
| `project` | The place that the declaration names for each doctype, such as a vault folder, a tracker, or a folder. Follow it exactly. |

- `<project>` is the name that the instructions give, else the folder name of the main worktree:
  the parent of `git rev-parse --path-format=absolute --git-common-dir`. Outside a git repo, it is
  the name of the current folder. A declaration can set another name.
- `<unit>` is `<KEY>_<slug>` when the work has a tracker key, else `<slug>`. To find a unit folder,
  match `<KEY>_*`. Make a new folder only when no match exists.
- When the strategy is set, write only to the place that it names. If it names no place for the
  doctype, or the write fails, stop and ask the user. Do not use `local` or `github` in its place.
  Use `local` only when the declaration says that local files are allowed, for all doctypes or for
  the doctypes that it lists.
- Never write to a `.ai/` folder in a repo.

A declaration:

```markdown
### Artifacts

Strategy: project. Specs and plans go to the task note in the vault folder `<path>/tasks/`.
Local files are allowed for reports and scratch.
```

## Check a plan

A caller can ask you to check a plan. Run `python3 scripts/check_plan.py <absolute plan path>` from this skill's
folder. Change no line of the plan. Return the exit code, each error line, and the last line, which
gives the count of open decisions. For a file with no YAML header, also say that a migration
request (below) moves it to the plan layout.

**Done when:** you returned the exit code, the errors, and the count of open decisions.

## Check a spec

A caller can ask you to check a spec. Run `python3 scripts/check_spec.py <absolute spec path>` from this skill's
folder. Change no line of the spec. Return the exit code, each error line, and the
`open questions: <n>` line.

**Done when:** you returned the exit code and the errors.

## Check a findings file

A caller can ask you to check a findings file. Run `python3 scripts/check_findings.py <absolute findings path>` from
this skill's folder. Change no line of the file. Return the exit code, each error line, and the
`open points: <n>` line.

**Done when:** you returned the exit code and the errors.

## Migrate a plan

A caller can ask you to migrate a plan in the old layout, which has no YAML header. Run
`python3 scripts/migrate_plan.py <absolute plan path>` from this skill's folder. It changes a file that has a
header in no way. Then run the check, and report each line that it names.

**Done when:** the file has a YAML header, and you reported the result of the check.

## Naming convention

Pattern: `{doctype}_{terse-description}.{ext}`

Examples:

| Doctype | Example filename |
|---|---|
| `plan` | `plan_auth-rewrite.md` |
| `findings` | `findings_bundler-comparison.md` |
| `scratch` | `scratch_api-sketch.md` |

`{terse-description}` is a short kebab-case slug derived from the task description — **unless** the
repo's context defines a tracking mechanism for the work, in which case prefer that identifier so the
file is traceable back to its source of truth.

- If the work has a defined tracker (a Jira/Linear key, a GitHub issue number, a changeset id,
  whatever the project uses), use it: `plan_PROJ-123.md`, `findings_gh-1421.md`.
- Otherwise fall back to the kebab-case slug: `plan_auth-rewrite.md`.

A tracking mechanism counts as "defined" when it's discoverable from context — named in the prompt,
the current branch, an open ticket, or the project's CLAUDE.md/conventions. Don't invent one; only use
a tracker that already exists.
