---
name: diagnose
description: Trace a bug with no obvious cause to a proven root cause. Applies no fix.
argument-hint: "[bug description | failing command]"
---

# Diagnose

1. **Reproduce.** Find the smallest command that shows the fault. Run it and keep the output. If you cannot make it fail, say so and stop.
2. **Narrow.** If it passed before, run `git bisect run` on the command. Else follow the code path from the symptom back to its source. Write each guess as one claim with one run that would disprove it. Run it.
3. **Prove.** The cause is the change that makes the command pass, and reverting it makes the command fail again. Make that change as a scratch edit, run both ways, and revert it. If two guesses fail on one premise, write the premise down and test it before the next guess.
4. **Report.** Give the cause, `file:line`, the commands with their output, and the fix. Do not apply the fix. If no guess survives, say the cause is unclear, and list what you ruled out.

Done when the user has a proven cause, or the list of what you ruled out.
