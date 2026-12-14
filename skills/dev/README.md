# dev

Ten commands and sixteen skills. Type `/dev:<name>`. A command calls a skill, and each skill also runs on its own.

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

| Skill | Does |
| --- | --- |
| `create-pr` | Push the branch and open a draft PR, or rewrite its body. `ship` calls it. |
| `qa-screenshots` | Run the manual checklist in a browser and add the screenshots to the PR. `test` calls it. |
| `review-pr` | Run `review` on someone else's PR, scoped to the ticket's ACs, re-check what was already said, and draft review comments with a Post, Ask, or Skip advice, plus a verdict. `refine` gives scores only. Posts after a yes. |
| `fix` | Fix a bug test-first. `test` calls it. |
| `diagnose` | Trace a bug to a proven root cause. `fix` calls it. |
| `loop-until` | Improve one measured number until a predicate holds. For a `refine` dimension, it calls `refine`. |
| `resolve-feedback` | Judge feedback on your PR, or take the picks from a walkthrough report, fix it with `refine`, and draft replies. Posts after a yes. |
| `refine-ticket` | Close the gaps in a ticket, and write a plain summary and lettered ACs back after a yes. `spec` calls it. |
| `scope` | Give a ticket or spec one verdict, SCOPED, SPLIT, or CLARIFY, and a points estimate. `spec` and `run` call it. |
| `interrogate` | Send adversaries to break the change, and keep only the findings that a re-run proves. `run` calls it when Damage scores worst. |
| `checkpoint` | Stop at a safe point, write the resume note into the plan, and make one wip commit. `run` calls it at each stop. |
| `verify` | Find the verification drivers for a diff, run each against the live app, and return the evidence paths, or `no driver`. |
| `why` | Answer why a line, a block, or a file is the way it is, from its commits and PR threads. Only reads. |
| `visualise-pr` | Show the `refine` scores as a walkthrough report: a radial chart, a before and after picture for each problem, and a prompt that your picks and replies build. It runs `resolve-feedback` on your own PR, else `provide-feedback`. `refine` offers it. |
| `provide-feedback` | Post the feedback that you picked on a walkthrough report as one review on someone else's PR. Posts after a yes. |
| `tidy-up` | Delete the local state of finished work in one repo, and fix the plan lines that it made stale. Deletes after you pick rows. |

Flow: `spec`, `plan`, `refine` on the plan, `build`, `review`, `refine` on the code, `ship`. `build` makes it work, `review` finds what is wrong, and `refine` makes it better. Run `refine` again when feedback arrives. `run` runs this flow from `scope` to `ship` in one go.
