# Engineering

Software engineering from an idea to a merged PR. Nine lifecycle commands sit on top. Each one
picks and runs the skills below it, so you can start from the command for your phase and go down a
level when you need control. Framework-agnostic and language-agnostic, except the persona
reviewers, which each review one kind of code.

```
/spec → /plan → /build → /test → /review → /ship
```

## Commands

Each command description starts with ★. The user, the agent, or another skill can start a command.
Between commands the agent does not stop. Inside a command it stops where that skill asks for a
yes, and it stops before each action on the pause list, such as a merge or a ready-for-review PR.

| Command | Phase | Runs |
|---|---|---|
| `/spec` | Define | `/refine-ticket` for a ticket key. For an idea: an interview to an explicit yes, then a spec with lettered ACs |
| `/plan` | Plan | `/start-ticket` with a ticket key or a spec |
| `/build` | Build | Every remaining step of the plan, one fresh subagent per step (or per run of small fix steps). Then a test and review loop until the `/ship` checks pass, then `/happy-path` and `/sad-path`. Open decisions wait in one batch. A review report's prompt adds a fix round |
| `/test` | Verify | `/tdd` for a bug or an untested seam, else `/happy-path`, then `/sad-path` when its guard matches |
| `/constraints` | Verify | Write `CONSTRAINTS.md` with a command behind each rule, then check each branch for a lowered bar |
| `/review` | Review | `/mob-review` on the branch, or `/review-pr` for a PR |
| `/webperf` | Verify | Measure a page, fix the worst bottleneck, measure again, keep or revert |
| `/code-simplify` | Review | Simplify the changed code with no change in behaviour, one change and one test run at a time |
| `/ship` | Ship | A go or no-go gate on plan, tests, review, and constraints, then `/create-pr` |

## Skills

| Skill | Phase | Purpose |
|---|---|---|
| `/work-on` | Router | Run a playbook of the commands from a ticket, several tickets built side by side into one stack, an idea, or a map to draft PRs. It stops only at the stops H0 to H5: the map, the spec, the plan, an open decision, an action on the pause list, and the `/retro` picks. |
| `/pick-next-task` | Discovery | Rank your team's open tickets by focus, priority, iteration, and effort. You pick up to three, then each is assigned, moved to in progress, and given its `/plan` command |
| `/refine-ticket` | Discovery | Grill out each ambiguity in a ticket, derive lettered ACs from its user story, and write a plain summary, then write both back to the ticket after one yes |
| `/scope-ticket` | Discovery | Size a ticket with cheap probes, then give one verdict (SCOPED, SPLIT, or CLARIFY) and offer a points estimate. On CLARIFY, `/refine-ticket` asks the questions, then the scope runs again. On a direct run, the split path hands off to `/split-ticket` |
| `/split-ticket` | Discovery | Split a ticket that is too big into pieces of 3 points or less, grouped into waves with a merge order. Write the split report, then create one sub-task per piece and a map of the sub-tasks after one yes |
| `/start-ticket` | Discovery | Refine a vague ticket with `/refine-ticket`, scope it, and split a big one with `/split-ticket`. Else claim its worktree, then write the plan with lettered ACs and a test approach for you to approve. On a sub-task, the plan takes its merge and stack order from the split map |
| `/claim` | Discovery | Find or create the worktree for a ticket, a PR, or a branch, then record it in the plan. Needs worktrunk (`wt`) |
| `/prototype` | Discovery | Build a throwaway prototype to answer a design question |
| `/implement` | Implementation | `/do-next` on the plan, one step. With no plan, implement a spec or tickets with `/tdd` at agreed seams |
| `/tdd` | Implementation | Red → green loop |
| `/diagnose` | Implementation | Trace a non-obvious bug to proven root cause, hand off to /fix |
| `/fix` | Implementation | Fix a broken behaviour found during manual QA, or each failed item of a QA report prompt, with one commit for each |
| `/squash-bugs` | Implementation | Fix a batch of QA bug tickets in parallel, one worktree and one subagent per ticket, then report every fix and every open decision |
| `/happy-path` | Closure | Write a manual QA checklist for the current changeset as an HTML report, with a setup table first. Its fail ticks build a `/engineering:fix` prompt |
| `/qa-screenshots` | Closure | Run a `/happy-path` checklist in your own browser, add a screenshot per item to the QA report, and append a Manual QA section with the images uploaded to the PR |
| `/resolve-conflicts` | Closure | Resolve git merge/rebase conflicts with history-aware context |
| `/create-pr` | Closure | Check the review for drift and the plan for untested conditions, write a body of one or two sentences (what changes and why), one visual, and the ticket link, then push and open a draft PR without asking |
| `/sync-docs` | Maintenance | Sync docs to code |
| `/domain-modeling` | Anytime | Build and sharpen the project's domain model (glossary, ADRs) |
| `/pr-news` | Anytime | Table what happened over a time period on your open PRs and your review requests, one table per repo |
| `/codebase-news` | Anytime | Table the notable changes in the current repo, or in some of its paths, over a time period, from the changelogs first, then the commit history |
| `/why` | Anytime | Answer why a line, a block, or a file is the way it is, from its commits and PR threads. Cites the author of each source and lists what the record does not answer. Only reads |
| `/codebase-design` | Anytime | Deep-module vocabulary the architecture skills compose |
| `/stand-up` | Anytime | Show your day as one table per epic, from your tickets, PRs, review requests, and branches, then write a news bulletin about the day |
| `/gazette` | Anytime | Print a one-page HTML newspaper for a time window from `/stand-up` and `/codebase-news` across your repos and each part of them, with each board, its sprint goal and sprint progress, a person filter, the CI weather, and an honour roll |
| `/mob-review` | Review | Run every in-scope persona over a branch or PR and write the ranked findings to an HTML report. On your own branch, it fixes each finding that has a fix, commits once, and reports what stays open. Its ticks on the open rows build the `/engineering:apply-review` prompt, or in a plan the `/engineering:build` prompt. On someone else's branch, it drops the nits, and its ticks build the `/engineering:post-review-comments` prompt. In a plan, it records the report in the review step |
| `/interrogate` | Review | Send panel adversaries to break the change, each in its own worktree. A script re-runs the command of each finding, and only a proven finding that breaks the intent stays in the report. Each other finding goes to the Dropped list with its reason. Applies no fix: the report's ticks build the `/engineering:fix` prompt |
| `/babysit` | Ship | Watch your PRs in the background. A CI or review change on a PR calls the notifier once and moves its chip on line 1 of the status line. A stack watches its lowest open PR |
| `/visualise-pr` | Review | Explain a PR or a finished branch against main in an HTML report. It starts broad, with a map of the repo and the themes of the change, then one subagent for each theme shows how it works in diagrams and pseudocode. Each theme lists its changes worst first, then mixed, then better, judged against named principles in five dimensions. Each node and `path:line` opens the code, and a script parses each diagram. No ticks and no fixes |
| `/refine-stack` | Review | Judge the whole changeset of a stack against the base of its bottom PR in five dimensions, with one lane for each dimension against `DIMENSIONS.md`. Add the steps of each red lane to the top branch's plan, and run `/build`, which commits each refactor on the top branch. No stop and no report. The `/work-on` map playbook runs it when the map is done |
| `/pr-scorecard` | Review | Score a PR or branch low, medium, or high on three risk dimensions (Radius, Complexity, Damage) and three excellence dimensions (Depth, Coupling, Tests). A risk agent and an excellence agent run in parallel, and each sends three lane subagents, one for each rubric file. A script makes the PR description table, two radar charts, and the split flag. The skill appends the joined action plan to the plan in flight, or writes a new plan, and writes an HTML report. `lizard` is optional for the Complexity lane |
| `/blast-radius` | Review | Find what a change can break outside its diff. Prove the one fact that makes it safe by a run, and name the rung of the five-rung ladder that it reached and the command that proved it. Gives the verdict `clear` or `risk`. Applies no fix. `/work-on` runs `/interrogate` on `risk` |
| `/benchmark` | Verify | Vet a performance number with seven checks: limiter, tuning, limits, errors, repeatability, relevance, and whether the work ran. Gives the verdict faster, slower, no measurable difference, or inconclusive, with the limiter or the gap. `/webperf` calls it on each measurement |
| `/loop-until` | Verify | Move one measured number to a stated predicate. Each try is one change and one measure, kept as one commit past noise with the gate green, else reverted. The harness is proven to separate cases, then frozen. Each try writes one row to the decision log. It stops at the predicate or on a surfaced dead end |
| `/verify` | Closure | Find the verification drivers that match the diff, with a script, and run each one against the live app. Returns the evidence paths, or `no driver`. `/test`, `/interrogate`, `/blast-radius`, and `/qa-screenshots` call it |
| `/create-verification-skill` | Closure | Write a verification driver for an app: a skill that launches the app, drives it the way a user does, and keeps the evidence. Checks the layout with a script and proves the driver by one run before it hands it over. `/verify` finds the driver from a diff |
| `/maintain-verification-skill` | Closure | Keep a verification driver true as the app changes: one source reader for each feature file, one live pass over every feature, then one commit of proven fixes. The outcome is `clean`, `changed`, or `blocked` |
| `/review-pr` | Review | Resolve a PR from its number, URL, branch, or ticket key, claim its worktree, sync it, run `/engineering:mob-review` there, then give the report path, whose ticks build the `/engineering:post-review-comments` prompt |
| `/post-review-comments` | Review | Post the rows you tick in a review report to the PR: apply your notes, show the drafts, then post them as one comment review and read them back |
| `/apply-review` | Review | Apply the rows you tick in a review report of your own branch: fix test-first, run the gates, commit once, push once, then reply on and resolve the ticked threads. Adds a result run to the report |
| `/sad-path` | Closure | Write a manual QA checklist that tries to break the changed forms and fields, as an HTML report with a setup table first. Each item cites a catalogue ID, and the fail ticks build a `/engineering:fix` prompt |
| `/pickup` | Closure | Confirm an open PR, claim its worktree, sync it by fast-forward only, then assess its open review threads into the review report, whose ticks build the `/engineering:apply-review` prompt |
| `/resolve-feedback` | Closure | Assess review feedback, pasted or from the open threads of a PR, and write a verdict, a recommendation, and a draft reply for each item to a review report. Its ticks build the `/engineering:apply-review` prompt. Applies no fix |
| `/improve-codebase-architecture` | Maintenance | Scan for deepening opportunities, HTML report, grill through picks |
| `/self-improve` | Maintenance | Mine a repo's fix commits, tracker bugs, review threads, failed CI runs, and the calibration backlog, put each proposal to you, apply the approved persona edits, and write a report and the repo's defect hotspots |
| `/update-personas` | Maintenance | Refresh the best-practice references of `persona-structure` against installed and current versions, lint any persona's structure, and apply the approved calibration backlog |
| `/retro` | Maintenance | Read a session, find what in the skills, hooks, rules, and steering slowed or misled the agent, then apply and commit the fixes the user picks |
| `/tidy-up` | Maintenance | Delete the local working state of finished work in one repo, and fix the lines in open plans that finished work made stale |

### Personas

Each persona has `disable-model-invocation: true`. Start one by name, or let `/engineering:mob-review` start it.

| Persona | Reviews |
|---|---|
| `persona-ac-check` | PR coverage of the acceptance criteria in a plan, a spec, or the ticket |
| `persona-analytics` | Product event tracking: over-tracking, naming, and missing milestones |
| `persona-api-integrity` | Frontend calls against the backend spec, handler, and permission checks |
| `persona-api-spec` | OpenAPI spec and code drift |
| `persona-charts` | Chart data edge cases: empty, gappy, time zones, axes, tooltips |
| `persona-correctness` | Logic errors that give a wrong result or a crash, each with a counterexample |
| `persona-decisions-log` | Conformance with the project's recorded design decisions |
| `persona-failure-paths` | Races and stale async state, swallowed and misrouted errors, and session expiry, network loss, other tabs, and deploys during a task |
| `persona-github-actions` | Workflow security and best practice |
| `persona-integration-test` | Playwright suites: in-app integration tests with MSW, and a standalone browser E2E suite against a real backend |
| `persona-performance` | Vue reactivity and composable call sites, TanStack query keys, invalidation, and caching, and shipped bytes and load timing |
| `persona-production-protector` | Production blast radius: feature gates, defaults, one-way changes, rollback |
| `persona-readability` | Comments, names with units, and type readability: casts, type gymnastics, and missing `readonly` |
| `persona-security` | XSS, tabnabbing, secrets, and sensitive data sent to logs |
| `persona-shell` | Shell correctness: exit statuses, quoting, pipes, and signals |
| `persona-structure` | Code quality, layering, and framework API currency: extraction, duplication, code smells, cross-layer coupling, and outdated APIs |
| `persona-skills` | Agent-instruction correctness in skills, agents, and `CLAUDE.md` |
| `persona-ui` | Accessibility, design tokens and reinvented components, i18n strings and keys, and UI copy: case against siblings and error messages that say how to recover |
| `persona-ui-input` | Form, input, and display edge cases: Enter, Escape, and submit, input bounds, typed and pasted characters, values that are missing, zero, or huge, URL state and Back, and file uploads and imports |
| `persona-tests` | What should be tested, rated by risk, how tests are built in any language, and Vitest unit-test quality and flaky tests |

## Principles

The 24 principles come from pstack. Each is a skill with `disable-model-invocation: true`, so it costs no context. Type one, such as `/principle-fix-root-causes`, or let `/work-on` read it by path. The index with the full "when it applies" lines is in [`work-on/SKILL.md`](skills/work-on/SKILL.md).

| Principle | Group | Applies when |
|---|---|---|
| `/principle-laziness-protocol` | Core | Refactoring, or about to add an abstraction or a layer |
| `/principle-foundational-thinking` | Core | Before logic: core types, data shape, and what concurrent actors share |
| `/principle-redesign-from-first-principles` | Core | A new requirement in an existing design |
| `/principle-attack-the-premise` | Core | Two fixes that share one premise failed the same gate |
| `/principle-subtract-before-you-add` | Core | Ordering an addition, a refactor, or a rewrite |
| `/principle-minimize-reader-load` | Core | Code that is hard to trace |
| `/principle-outcome-oriented-execution` | Core | A planned rewrite or migration |
| `/principle-experience-first` | Core | A product, UX, or scope tradeoff |
| `/principle-exhaust-the-design-space` | Core | A decision with no precedent |
| `/principle-build-the-lever` | Core | Any non-trivial work |
| `/principle-model-the-domain` | Architecture | Stateful logic, or code with many branches |
| `/principle-boundary-discipline` | Architecture | Validation, error handling, and adapters |
| `/principle-type-system-discipline` | Architecture | Types and signatures in a typed language |
| `/principle-make-operations-idempotent` | Architecture | Commands and loops that run amid crashes and retries |
| `/principle-migrate-callers-then-delete-legacy-apis` | Architecture | A new internal API while old callers exist |
| `/principle-separate-before-serializing-shared-state` | Architecture | Concurrent writers to one target |
| `/principle-prove-it-works` | Verification | Before you say a task is done |
| `/principle-fix-root-causes` | Verification | Debugging |
| `/principle-sequence-verifiable-units` | Verification | Multi-step work, and stacked commits and PRs |
| `/principle-test-behavior-not-implementation` | Verification | Writing, changing, or keeping a test |
| `/principle-explain-the-number` | Verification | Before you trust a measured number |
| `/principle-guard-the-context-window` | Delegation | Context is filling up |
| `/principle-never-block-on-the-human` | Delegation | About to ask on reversible work |
| `/principle-encode-lessons-in-structure` | Meta | The same instruction written a second time |

## Installation

```json
{
  "enabledPlugins": {
    "engineering@xxkeefer-skills": true
  }
}
```

Requires `primitives@xxkeefer-skills`. Install `utility@xxkeefer-skills` and run `/install-rules`
too, so the `pause-list.md` rule stops the agent before a merge, a ready-for-review PR, or a posted
comment.
