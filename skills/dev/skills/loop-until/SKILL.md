---
name: loop-until
description: Improve one measured number until a stated predicate holds, keeping or reverting each change.
argument-hint: "<measure> until <predicate>"
---

# Loop Until

1. **Target.** Get the measure (a command that prints a number), the predicate (such as "below 200 ms" or "coverage at least 90"), and the try limit (default 10). Ask for each one that is missing. If the measure is a `refine` dimension, run `/dev:refine <target> <dimension>` and stop: it loops by itself until that dimension scores best.
2. **Baseline.** Run the measure five times under the same conditions, or once if it is an exact count. Record the median and the range. Stop if the predicate already holds.
3. **Try.** Make one change, aimed at what limits the number. Run the tests. Run the measure as in step 2.
4. **Judge.** Keep the change only if the number improves by more than the baseline range and the tests pass. Else revert it. Commit a kept change with the before and after numbers.
5. **Loop** to step 3. Stop when the predicate holds, the limit is reached, or two tries in a row are reverted. In the last two cases, say what limits the number, and ask the user what to do.

Never change the measure or the predicate to pass. Never change a spec AC, and never skip, delete, or loosen a test.

Done when the predicate holds, or the user has the report and has answered.
