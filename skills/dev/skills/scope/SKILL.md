---
name: scope
description: Give a ticket or a spec one verdict, SCOPED, SPLIT, or CLARIFY, and a points estimate, from probes of the code.
argument-hint: "<ticket key | spec location>"
---

# Scope

Answer one question: does this hold one goal that fits in one reviewable PR? Size the work, and leave the design to `plan`. Search, count, and read signatures. Read no file end to end, and write no code.

1. **Read.** Read the ticket or spec, its ACs, and its linked tickets. Write the goal as one sentence with no "and". If you cannot, it holds two goals.
2. **Judge.** Assume that it is broader than it claims. Each of these is a split signal:
   - more than six ACs, or ACs that could each ship alone
   - a vague scope word with no bound: "improve", "clean up", "everywhere", "all X"
   - more than one app or package
   - build, rollout, and cleanup of a flag in one ticket
   - a refactor and a feature, or a dependency bump and app changes, in one ticket
   - a migration of many call sites that no AC states
   - an AC that cannot pass until someone investigates

   Keep it whole when no cut gives slices that each work end to end, or when the change is big but atomic, such as a codemod. Keep it whole when the parts share one goal and differ only in kind, such as a new lint rule, the code it fixes, and the cleanup. Those parts become commits in one PR, not tickets.
3. **Probe.** In one parallel batch, run `git grep -l`, `git grep -c`, `git ls-files`, and `git log` on what changes. Count the files, the call sites to move, and the subsystems. Leave out generated files, lockfiles, and the edits that a rename, a codemod, or a lint fix makes. Place it in one row:

   | Points | Lines | Files | Subsystems |
   | --- | --- | --- | --- |
   | 1 | under 150 | up to 5 | 1 |
   | 2 | 150 to 400 | up to 10 | 1 |
   | 3 | 400 to 600 | up to 20 | up to 2 |
   | 5 | over 600, or over 20 files | | up to 2 |
   | 8 | over two of these limits | | over 2 |

   Between two rows, take the larger, and name the probe that would settle it. More than 15 call sites that each need their own logic also crosses a limit.
4. **Verdict.** Give exactly one:
   - **SCOPED:** one goal at 3 points or less, or 5 with a one-line reason.
   - **SPLIT:** give the slices in order. Each has one goal, works end to end once merged, names its files, has 1 to 3 lettered ACs, and is 3 points or less. Each parent AC is in exactly one slice. Slice 1 is the narrowest path a user can exercise.
   - **CLARIFY:** the ACs are too vague to size. Give each question that blocks the size, with your guess.
5. **Estimate.** If the tracker has a points field, compare it with the estimate. A blank field: show the estimate, and write it after a yes. A different value: show both, and write nothing.

Judge only size and split. Correctness and design belong to the review. Never change, drop, or reword a spec AC.

Done when the user or the caller has one verdict, the points, and the goal sentence, with the slices for SPLIT.
