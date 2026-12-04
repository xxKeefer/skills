---
name: scorecard
description: Score a change on six counted dimensions, give one action plan, and fix the excellence gaps.
argument-hint: "[PR | branch | path | repo]"
disable-model-invocation: true
---

# Scorecard

Score the quality of a change. Risk is how much human effort it needs, and `low` is best. Excellence is how well it is made, and `high` is best. Score each dimension `low`, `medium`, or `high` from counted facts, never from feel. Two runs on one diff must agree. When two scores fit, give the worse one.

1. **Scope.** A PR or branch: `BASE` is the merge base with its target, `HEAD` is the tip. Read a file at head with `git show HEAD:<path>`. A path or `repo`: score the files there as they are, and skip Radius and Damage. No diff: say "no changes" and stop.
2. **Count.** One fact set for each dimension. Run the commands. Do not read the whole diff to guess.

| Dimension | Count | Best | Middle | Worst |
| --- | --- | --- | --- | --- |
| **Radius** | changed files, changed lines, files outside the diff that use a changed export, changed files that 3 or more files import, public surface (API, schema, config key, file format, CLI flag) | 5 files, 200 lines, no shared file, no public surface | between | over 15 files, or 600 lines, or a public surface, or 3 shared files, or an export used in 10 files |
| **Complexity** | worst cyclomatic number, longest function, most parameters, deepest nesting, a function that does two jobs. Use `lizard` if installed, else count by eye | cyclomatic 10, 60 lines, 5 parameters, nesting 3, no mixed job | between | cyclomatic over 15, or 100 lines, or 7 parameters, or nesting over 5 |
| **Damage** | Can one revert undo it? Does it change what a user sees, pays, or stores? Does it write, migrate, or delete data? Does it touch secrets, auth, billing, or deploy files? Does it fail loudly? | docs, tests, or a refactor, and a clean revert | a user effect with a clean revert and a loud failure | data or trust, or no clean revert, or a silent failure on a common path |
| **Depth** | new modules with their exports and lines, thin modules (3 or more exports under 30 lines, or only forwards calls), pass-through functions, export growth with no new behaviour | no thin module, no pass-through, exports flat or falling | between | 2 thin modules, or 3 pass-throughs, or exports up 5 with nothing behind them |
| **Coupling** | imports added, a cycle, a module that gains 5 or more importers, a module with 8 or more imports, a hidden link (shared global, event name, string key), a lower layer that imports a higher one | no cycle, no hidden link, no layer break, added edges form a tree | between | any cycle, or 2 hidden links, or 2 layer breaks, or a fan limit passed |
| **Tests** | changed behaviours with and without a test that fails when it breaks, the mix by level, tests of private details, flaky tests (time, order, network, unseeded random, shared file), loosened tests | all covered, pyramid mix, no private test, no flaky test, none loosened | between | any flaky test, or half uncovered, or a loosened test with no reason |

   Radius, Complexity, and Damage score `low` for best and `high` for worst. Depth, Coupling, and Tests score `high` for best and `low` for worst. The middle is always `medium`.
3. **Evidence.** Give each score one line with the counts that decided it, such as `9 files, 310 lines, 1 shared file`.
4. **Action.** For each dimension short of best, give one imperative sentence that makes it better, such as the one function to split, the one edge to cut, or the one test to add. Rank by worst score. When Radius or Complexity is worst, add "consider a separate PR for that cut".
5. **Report.** Print a table of the six scores with one square row: green is best, yellow is medium, red is worst. Add the effort for risk (all low: auto approve, all medium: a quick look, any high: careful attention) and the feedback for excellence (all high: none, any medium: questions, any low: changes requested). Then print the evidence and the ordered actions.

On an open draft PR, put the table under `## Scorecard` in its description and keep the rest. On any other PR, print it and ask first.
6. **Improve.** Only after a yes, and only the actions for Complexity, Depth, Coupling, and Tests. Behaviour must stay the same. Run the tests first, and stop if they fail. Read the callers, tests, and history of each target, since code that looks needless can hold a bug fix. If you cannot find the reason, ask and keep it. Make one change, run the tests, and revert it if one fails. Score again, and commit only a change that moved its dimension up. Radius and Damage actions are for the human.

Done when all six scores have counts, every score short of best has an action, and each improvement is committed with a passing run or reverted with a reason.
