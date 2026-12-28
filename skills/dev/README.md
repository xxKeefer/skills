# dev

Eleven commands and nineteen skills. Type `/dev:<name>`. A command calls a skill, and each skill also runs on its own, except the ones that only the agent can start.

| Command | Does |
| --- | --- |
| `spec` | Turn a ticket or an idea into a confirmed spec with lettered ACs. |
| `plan` | Turn a spec or a ticket into vertical steps, one worktree for each ticket. |
| `build` | Run the plan test-first, then loop test and review until the branch is ready. |
| `test` | Prove a change works. A bug gets a failing test first. |
| `refine` | Improve a plan or built code in a loop until seven counted dimensions pass. |
| `review` | Find bugs, defects, and breaks from the repo's conventions on six axes: Intent, Correctness, Security, Production, Experience, Conventions. Each finding is proven by a run or a cited rule. |
| `webperf` | Measure a page, fix one bottleneck, measure again, keep or revert. |
| `ship` | Check that the branch is ready, then open a draft PR. |
| `run` | Take a spec through `scope`, `plan`, `refine`, `build`, `review`, `refine`, and `ship` to a draft PR, under the repo's and the tracker's rules. Offers `retro` at the end. |
| `retro` | Read a session, find what slowed the agent, and apply the approved fixes to the dev skills or your instructions. |
| `sync-main` | Bring a branch or a stack up to date with the default branch. A router: it picks the skill that fits, and runs it. |

| Skill | Does |
| --- | --- |
| `create-pr` | Push the branch and open a draft PR, or rewrite its body. `ship` calls it. |
| `qa-screenshots` | Run the manual checklist in a browser and add the screenshots to the PR. `test` calls it. |
| `fix` | Fix a bug test-first. `test` calls it. |
| `diagnose` | Trace a bug to a proven root cause. `fix` calls it. |
| `loop-until` | Improve one measured number until a predicate holds. For a `refine` dimension, it calls `refine`. |
| `resolve-feedback` | Judge feedback on your PR, or take the picks from a `review-pr` report, fix it with `refine`, and draft replies. Posts after a yes. |
| `refine-ticket` | Close the gaps in a ticket, and write a plain summary and lettered ACs back after a yes. `spec` calls it. |
| `scope` | Give a ticket or spec one verdict, SCOPED, SPLIT, or CLARIFY, and a points estimate. `spec` and `run` call it. |
| `interrogate` | Send adversaries to break the change, and keep only the findings that a re-run proves. `run` calls it when Damage scores worst. |
| `checkpoint` | Stop at a safe point, write the resume note into the plan, and make one wip commit. `run` calls it at each stop. |
| `verify` | Find the verification drivers for a diff, run each against the live app, and return the evidence paths, or `no driver`. |
| `why` | Answer why a line, a block, or a file is the way it is, from its commits and PR threads. Only reads. |
| `review-pr` | Review a PR, yours or someone else's, as a walkthrough report of its seven `refine` scores: a radial chart, a before and after picture for each problem, the gain and the advice for each action, and prompts that your picks and replies build. Picks go to `resolve-feedback`, and replies and comments go to `provide-feedback`. `refine` offers it. |
| `provide-feedback` | Post what you chose on a `review-pr` report: one review on someone else's PR, or your replies and resolves on your own. Posts after a yes. |
| `tidy-up` | Delete the local state of finished work in one repo, and fix the plan lines that it made stale. Deletes after you pick rows. |
| `sync-branch` | Merge the latest default branch into a branch that is in no stack, resolve the conflicts, run the checks, and push. Asks on a conflict where both sides change the logic. Only the agent can start it, through `sync-main` or your request in chat. |
| `sync-stack` | Rebase a stack onto the latest default branch, run the checks, and push it. Shows one table: the base, the CI failures sorted by cause, and the open threads of each PR. Asks before the push when another person wrote part of the stack. Only the agent can start it, through `sync-main` or your request in chat. |
| `implicit-state` | Find implicit state machines, prove which invalid transitions retries and async order can reach, and write a report. Changes no app code. |
| `sharpen` | Deep dive one topic, or one axis of a report, and return a verdict on the finding, the measure, and the advice, with options and a prompt. Changes nothing. |

Flow: `spec`, `plan`, `refine` on the plan, `build`, `review`, `refine` on the code, `ship`. `build` makes it work, `review` finds what is wrong, and `refine` makes it better. Run `refine` again when feedback arrives. `run` runs this flow from `scope` to `ship` in one go.
