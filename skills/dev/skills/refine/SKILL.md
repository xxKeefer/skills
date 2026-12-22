---
name: refine
description: Refine a plan or built code in a loop until seven counted dimensions pass.
argument-hint: "[plan location | PR | stack | branch] [dimension [predicate]]"
---

# Refine

Loop on the work until it is tight. Run it on the plan before the build, on the built code before a human reads it, and when feedback arrives.

Each dimension scores `good`, `poor`, or `ok`. `good` meets the Best column, `poor` meets the Worst column, and `ok` is anything else. Score from counts, never from feel. When two scores fit, give the worse one.

| Dimension | Count | Best | Worst |
| --- | --- | --- | --- |
| **Radius** | themes (goals that a reviewer can read apart), logic lines (leave out imports, renames, moves, codemod or lint-fix output, lockfiles, generated files, and lines that the diff only deletes), outside users of a changed export in a published package, API, or schema | 1 theme, under 300 logic lines, no published surface | 3 or more themes, or over 800 logic lines |
| **Complexity** | worst cognitive complexity, own lines of a function (leave out comments, blank lines, and the functions inside it), parameters, nesting, a function with two jobs | 10, 60 lines, 5, 3, none | over 15, 100 lines, 7, or nesting over 5 |
| **Damage** | clean revert? change to what a user sees, pays, or stores? data written, migrated, or deleted? secrets, auth, billing, deploy? fails loudly? confirmed breaks outside the diff? the safety fact, proven by a run? | docs, tests, or a refactor, and the safety fact proven by a run | data or trust touched, no clean revert, a silent failure, or a confirmed break outside the diff |
| **Depth** | new modules with exports and lines, thin modules (3 or more exports under 30 lines), pass-throughs | no thin module, exports flat or falling | 2 thin modules, or 3 pass-throughs |
| **Coupling** | imports added, cycles, fan-in of 5 or more, fan-out of 8 or more, hidden links, a lower layer that imports a higher one | added edges form a tree | any cycle, or 2 hidden links or layer breaks |
| **Tests** | changed behaviours with a test that fails when they break, tests of private details, flaky tests, loosened tests | all covered, none flaky | any flaky test, half uncovered, or one loosened |
| **Performance** | components or nodes mounted per list row, DOM that CSS hides but leaves mounted, bytes added to what ships, listeners or timers added, work per item inside a loop or on each update | no extra mount per row, nothing hidden but mounted, under 5 KB added, no new listener or timer | a hidden copy of a list or table, over 50 KB added, a listener or timer with no cleanup, or per-item work that grows with the list on each update |

1. **Target.** A plan (a file or a ticket section): score the change that it describes. Count the files and lines that its steps name, the modules and exports they touch, the gates that guard data and auth, and the test conditions for each AC. A stack, a PR, a branch, or no argument: score each PR (else the branch) against its base, and Radius per PR. Actions that the caller passes count as extra actions.
2. **Score.** Start seven fresh subagents in parallel, one for each dimension. With a named dimension, start one, fix only its action, and stop when it meets the caller's predicate, else `good`. Each gets only its row, the target, and read access. Each returns its score, the counts, and one imperative action. With the action it returns the gain (the score before and after, or that the score does not move), and whether the action is worth doing, with the reason. With no action, it says why there is none. Each link or risk it counts cites a `file:line`, and one that the type checker or a test catches does not count. Run the commands. Do not read the diff to guess.

   The Damage subagent also looks past a symbol search: library source and its pinned version, start-up and async order, data that other code reads (an API response, a column, a wire format), feature flags, and code three calls downstream. It cites a `file:line` for each risk, and lists each one as confirmed or cleared, with the reason. It finds the one fact that makes the change safe, and on code, proves it with a script or test that exits non-zero when the fact is false. It returns the command and its output, or says why the fact is unproven. An unproven fact scores no better than `ok`.

   The Radius subagent sorts each changed file as change (new behaviour or API), update (mechanical edits that the change forces), or cleanup (removals), and counts the themes from the change files. A mechanical line costs a reviewer a glance, so it reports the update count but does not score it. On a PR in a stack, it reads the PRs above it, and code that one of them uses is not unused.

   The Complexity subagent measures each changed function with the complexity tool that the user's instructions name. With none, it counts by reading, and says that the counts are estimates. It measures the base and the head. A count that was past its Best limit on the base does not score, unless the PR raises it by more than 20% or takes it past the Worst limit. A function that had two jobs on the base scores only when the PR adds a job. It still reports each old excess, with both counts. Own lines can hide a wrapper that does too much, so it reads each changed wrapper, and names each job.

   The Performance subagent reads the code that the target mounts, not only the diff, and counts how many times a row component mounts for one render. On a web UI target it first reads any web-platform performance guidance that the session has. It names a measure for each claim, such as a profile or a mount count, or says it did not measure.
3. **Stop.** A plan is tight when no dimension is `poor`. Code is ready when at least five of seven are `ok` or `good` and the tests pass. Stop after five rounds, or when a round moves no score, and say what blocks.
4. **Fix** the action of the worst dimension, Damage first. On a plan, edit the plan: split a step, add a test condition, add a gate, merge a thin module. On code, write the test first, make one change, run the tests, and revert it if one fails. Read the callers and history first, since code that looks needless can hold a bug fix. A Radius action needs the user's choice, so do not apply it. The action is one PR with one commit for each theme, in the order change, update, cleanup, so that a reviewer reads one commit at a time. Offer a stack only when one theme must merge and deploy before the next can work, such as an API or a migration that must be live first. Split a stack by theme, never by app or layer, since a layer PR adds code that nothing uses yet. Give a scope cut as the other option. Put both in the report as one decision, and apply the pick. On code that is not the user's, the Radius action is the order to read the commits or files in, with the update files last, not a request to split. On code that is not the user's, or when the caller wants only scores, fix nothing: return each action with its gain and its advice, and drop none. When one score is still running after the others are done, return the others, and pass on the late one when it arrives.
5. **Loop** to step 2 with fresh subagents.
6. **Report.** Print the seven scores for each round, the changes kept and reverted, the safety fact with its command, each action not applied with its gain and the reason, each confirmed outside break, and the open decisions. On a PR or a branch, offer `/dev:review-pr` to show the scores as a walkthrough report.

Never lower the bar: do not skip, delete, or loosen a test to move a score. Never change, drop, or reword a spec AC to move a score. If one looks wrong, ask the user.

Done when the stop test holds or a limit stopped the loop, and the user has the report.
