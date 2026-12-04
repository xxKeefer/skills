# Engineering

Software engineering from an idea to a merged PR: nine lifecycle commands, and the skills they run.
Framework-agnostic and language-agnostic, except the persona reviewers.
[ADR 0013](../../docs/adr/0013-one-engineering-domain.md) merged `developer` and `code-review`
into this domain.

## Dependencies

Engineering skills call `/grill`, `/write-to-file`, `/write-report`, `/look-up`, `/do-next`, and
`/update-plan` from the `primitives` plugin, so install it too.

`pr-scorecard` is an isolated module. It reads only primitives (`/write-report`, `/write-to-file`), and no other skill calls it or names it.

## Skills

[`README.md`](README.md) holds the only skill table for this domain. Edit a row there.

[`TEST-APPROACH.md`](TEST-APPROACH.md) holds the risk and technique method. `start-ticket`
and `tdd` read it. `self-improve` uses the same defect tokens, so a change to a token
needs the same change there.

## Shared files

Each file below holds steps that more than one skill uses. A change to a file changes every skill
that reads it.

| File | Read by |
|---|---|
| [`CHANGESET.md`](CHANGESET.md) | `happy-path`, `sad-path`, `fix`, `sync-docs` |
| [`DIMENSIONS.md`](DIMENSIONS.md) | `visualise-pr`, `refine-stack` |
| [`DRAFT-SCAN.md`](DRAFT-SCAN.md) | `create-pr`, `refine-ticket`, `post-review-comments` |
| [`PR-HANDLE.md`](PR-HANDLE.md) | `review-pr`, `pickup` |

## Commands

The nine commands (`spec`, `plan`, `build`, `test`, `constraints`, `review`, `webperf`,
`code-simplify`, `ship`) are the entry points.

- Each command has no `disable-model-invocation`, so the user, the agent, or another skill can
  start one. The pause list rule, not the flag, marks where the agent stops for the user.
- Each description starts with `★ `, so the commands stand out in the terminal list. A skill that is
  not a command has no ★.
- A command picks a skill and runs it by name. It holds no step that a skill below it already holds.
  When a skill changes its input or its return, check each command that runs it.
- `build`, `webperf`, `constraints`, and `code-simplify` hold their own steps, because no skill
  below them does the work. `build` runs the steps of a plan in subagents through `STEP.md`, and
  loops test and review. `implement` is the skill for one step.
- `work-on` is not a command, because it runs the commands. It has no ★. It picks a playbook from
  `work-on/playbooks/` and calls the commands in order. When a command changes its input, its
  return, or where it stops, check each playbook.

## Tool roles

A skill names a tool by its role, never by product: the tracker, the code host, the browser. It
finds the tool in this order:

1. The repo's `## Agent skills` block, which `/set-up-dev-workflow-skills` writes.
2. The `## Tools on this machine` block in the user's global instructions. A row there can point to
   a notes file on the machine that holds the queries, field names, and statuses.
3. Ask the user.

Employer detail, such as project keys, custom field IDs, and team names, goes in the machine notes
file. It never goes in a skill. When a role has no tool on a machine, a skill skips the step that
needs it and says so.

## Composed by other skills

Skills in `utility`, and other engineering skills, call these skills by name. Before you change one, keep what the last column names, or change each caller in the same
commit.

| Skill | Called by | Must keep |
|---|---|---|
| `claim` | `start-ticket`, `split-ticket`, `squash-bugs`, `review-pr`, `pickup` | Its return (path, branch, plan), the `worktree` and `branch` header keys that `/do-next` reads, and the search for a plan whose file name holds the key |
| `build` | `mob-review`, and the prompt of its report in a plan | The `D` and `N` entry format in `STEP.md`, the `Plan` meta key that it reads from the report, and the decision log (`decisions_<KEY>.tsv`) that its steps write through `/update-plan` and that `/sitrep` and `/retro` read |
| `codebase-design` | `improve-codebase-architecture` | Its glossary terms |
| `domain-modeling` | `improve-codebase-architecture`, the domain doc that `utility:set-up-dev-workflow-skills` installs | The `CONTEXT.md` and ADR formats |
| `fix` | `diagnose`, the QA checklists of `happy-path` and `sad-path`, the `interrogate` report | Its input: a description of what is broken, or a QA report prompt (`@<report> <IDs>`) |
| `tdd` | Each step of a `start-ticket` plan that changes behaviour | These two lines in `SKILL.md`: "A seam that the plan step names is agreed" and "Test the conditions whose IDs the step names" |
| `diagnose` | The user. `squash-bugs` writes its hunt docs to the same path | The findings file `findings_<KEY>.md`, written with `/write-to-file`, doctype `findings` |
| `interrogate` | The `work-on` playbooks, after the build | Model invocation (no `disable-model-invocation`), its `@<plan path>` argument, and the `/write-report` kind `interrogate` |
| `blast-radius` | The `work-on` playbooks, after the build | Model invocation (no `disable-model-invocation`), its `@<plan path>` argument, and the verdict words `clear` and `risk` |
| `verify` | `test`, `interrogate`, `blast-radius`; `qa-screenshots` runs only its `find_drivers.py` | Model invocation (no `disable-model-invocation`), the `no driver` return, and the `find_drivers.py` output: one driver path per line |
| `happy-path` | `sad-path`, which adds its run to the same report | Model invocation (no `disable-model-invocation`), and the `/write-report` kind `qa`, so that both runs write to one file |
| `refine-stack` | The `work-on` map playbook, when the map is done | Model invocation (no `disable-model-invocation`), and its `@<plan path>` argument |

## Personas

The review panel is a set of code reviewers. Each `persona-*` skill reviews one broad lane of a
diff, such as readability, UI, or performance. A merged lane keeps each old narrow lane as a section
of its `SKILL.md` or as a `references/<old lane>.md` file, and a rule keeps its old lane name, such
as `naming 3`. `mob-review` runs `scripts/panel.py` to pick the lanes from the persona frontmatter,
runs them in parallel, and merges their findings into one ranked HTML report. `update-personas` keeps the
personas accurate. `self-improve` mines a repo's fixes, tracker bugs, review threads, CI failures,
and the calibration backlog for persona edits, and `update-personas` applies the ones you approve.
It also writes the repo's defect hotspots, which `persona-tests` reads.
`sad-path` turns the test data of the edge-case personas into a manual QA checklist in HTML.
The rules below bind the `persona-*` skills only.

### The agnostic bar

The repo's North Star is everything-agnostic. A persona is a review lane for one kind of code, so
it can name languages, frameworks, libraries, and public tools (Vue, TanStack Query, Express,
Prisma, Playwright, Sentry, PostHog, GitHub Actions). A persona names no employer or client
code:

- no company, product, team, or person names
- no internal repo names, file paths, package names, component names, or API names
- no ticket keys, PR numbers, wiki page IDs, or links to private repos
- no history notes that say where a rule was seen. The rule stands on its own

A persona does not restate an employer's internal docs, even with the names removed. No regex
checks this rule, so it binds whoever imports a persona.

Where a rule depends on a project choice (the design-system component for an input, the app's
error taxonomy, the analytics wrapper), describe the role and let the reviewer find the project's
own name in the repo (`CLAUDE.md`, `AGENTS.md`, `package.json`, the code).

The repo's pre-commit hook checks the name rules on every commit. The root `README.md` tells you
how to turn it on. To run it by hand, run `.githooks/pre-commit` from the repo root.

### Rules for editing personas

- A persona's directory name must match its `name:` and its row in the
  `mob-review` panel table ([`PANEL.md`](skills/mob-review/PANEL.md)).
- Every `persona-*` keeps `disable-model-invocation: true`. Only `mob-review` or the user starts
  one.
- Keep the section order: Guard, Scope, What you review, Out of lane, Severity, Output.
- Every persona follows [`PERSONA-CONTRACT.md`](PERSONA-CONTRACT.md). The first line under the
  frontmatter is this pointer, word for word: "Read
  [`PERSONA-CONTRACT.md`](../../PERSONA-CONTRACT.md) before you start, and follow every rule in
  it."
- Do not copy contract text into a persona. Scope holds only the lane paths and the lane's own
  reads. Output holds the category slug, the anchor when it is not the changed line, what `detail`
  and `suggestion` hold, and any grouping rule.
- `mob-review` parses the contract's JSON. A change to that JSON needs the same change to
  `mob-review` Steps 4 and 5.
- A persona `SKILL.md` over 10 KB is sprawl. When an edit takes it over, move what only some diffs
  need, such as one file type, examples, or stack facts, to `references/`. Leave one line that
  says when to read the file. A moved rule keeps its number. What every diff needs stays inline,
  even when the file stays over 10 KB.
- Never renumber a rule. Findings and other personas cite rules by number. Give a new rule the
  next number in its section. A removed rule leaves a gap.
- Every rule must be checkable against a changed line in a diff.
- A persona's frontmatter holds its guard for `mob-review/scripts/panel.py`: `guard-files` (globs,
  where a leading `!` excludes), `judge-hunks` (regexes over the changed lines), and `panel-model`
  (`reviewer` or `mechanical reviewer`). A lane with no `guard-files` is a judge lane on every diff.
  Quote each glob and regex in single quotes. Inside the quotes, write a leading `"` as `["]`,
  because the spec fails an item that starts with a quote. A guard change needs the same change to
  the Guard section and the frontmatter. Then run
  `python3 skills/engineering/skills/mob-review/scripts/panel.spec.py`.
- `sad-path` reads the Guard of each lane it lists, and links that lane's `fixtures.md` and
  `catalogue.md`, such as `persona-ui-input/references/text-input/fixtures.md`. A move or rename of those files needs
  the same change in `sad-path`.
- Inside a persona, `$SKILL_DIR` means that persona's own directory. `mob-review` tells each
  subagent the absolute path.

## Principles

A principle is one of the 24 pstack `principle-*` skills in this domain. Rules:

- Each principle keeps `disable-model-invocation: true`, and a `name` equal to its folder name. A principle is never a rule file, because a rule loads into every session.
- A principle is a short rule with a test question. Keep its body under 2 KB, in STE and Australian English.
- `work-on/SKILL.md` holds the index: five groups (Core, Architecture, Verification, Delegation, Meta), and one "when it applies" line for each principle. A new, renamed, or removed principle needs the same change in the index and in the `README.md` table.
- Run `python3 skills/engineering/skills/work-on/scripts/check_principles.py <repo root>` after each change. It checks the folder set, the flag, the name, and the index. A change to the folder set also needs a change to its spec and its `EXPECTED` list.
- A skill that applies a principle without the router names it in bold, with a sibling path such as `../principle-fix-root-causes/SKILL.md`. A rename needs the same change in each such skill.
- `never-block-on-the-human` points at the `pause-list.md` rule. `guard-the-context-window` points at subagents and `/checkpoint`.

## Loading

The marketplace loads this domain in place from the repo
([ADR 0001](../../docs/adr/0001-how-plugins-load.md)). An edit is live at the next session start,
or after `/reload-plugins`. The entry in `installed_plugins.json` is a record. It does not decide
what loads.
