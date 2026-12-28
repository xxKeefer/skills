---
name: diagnose
description: Trace a bug with no obvious cause to a proven root cause. Applies no fix.
argument-hint: "[bug description | failing command]"
---

# Diagnose

1. **Expect.** Write one line: who should see what, and what they see now. Take it from the ticket, the design, or the permission rules, not from the code. If none of them says, ask.
2. **Reproduce.** Find the smallest command that shows the fault. Run it and keep the output. If you cannot make it fail, say so and stop.
3. **Narrow.** If it passed before, run `git bisect run` on the command. Else follow the code path from the symptom back to its source. Write each guess as one claim with one run that would disprove it. Run it.
4. **Prove.** The cause is the change that makes the command pass, and reverting it makes the command fail again. Make that change as a scratch edit, run both ways, and revert it. If two guesses fail on one premise, write the premise down and test it before the next guess.
5. **Report.** Write for the reader by [`PLAIN.md`](../../PLAIN.md). Read it before you write. Give the expected behaviour, the cause, `file:line`, the commands with their output, and the fix. Name the side that owns the fix, such as the frontend, the backend, or both. Check the expected line against each side before you name one. When another team owns it, draft a comment for them in five sentences or fewer, and post nothing. Do not apply the fix. If no guess survives, say the cause is unclear, and list what you ruled out.

Done when the user has a proven cause and the side that owns the fix, or the list of what you ruled out.
