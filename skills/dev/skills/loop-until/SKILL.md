---
name: loop-until
description: Improve one measured number until a stated predicate holds, keeping or reverting each change.
argument-hint: "<measure> until <predicate>"
---

# Loop Until

1. **Target.** Get the measure (a command that prints a number), the predicate, and the try limit (default 10). Ask for each one that is missing. If the target says "ready" or "done", the measure includes a `refine` run of the built code. If the measure is a `refine` dimension, run `/dev:refine <target> <dimension> <predicate>` and stop: it loops until the predicate holds.
2. **Baseline.** Run the measure five times under the same conditions, or once if it is an exact count. Record the median and the range. Stop if the predicate already holds.
3. **Try.** Make one change, aimed at what limits the number. Run the tests. Run the measure as in step 2. With several items, build them in order from their Plans (if `/dev:build` is unavailable, say so once), and run `/dev:checkpoint` after each item.
4. **Judge.** Keep the change only if the number improves by more than the baseline range and the tests pass. Else revert it. Commit a kept change with the before and after numbers.
5. **Loop** to step 3. Stop when the predicate holds, the limit is reached, or two tries in a row are reverted. In the last two cases, say what limits the number, and ask the user what to do.

Never change the measure or the predicate to pass. Never change a spec AC, and never skip, delete, or loosen a test.

Done when the predicate holds, or the user has the report and has answered.
