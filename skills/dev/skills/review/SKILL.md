---
name: review
description: Review a branch or a PR diff. Ranked findings, no praise.
argument-hint: "[PR number | URL | branch]"
disable-model-invocation: true
---

# Review

1. **Get the diff.** A PR number or URL: `gh pr diff` and `gh pr view`. A branch, or nothing: the diff of the current branch against its base. Read the plan or spec if one exists.
2. **Read the code around the diff**, not only the changed lines. Check each of these:
   - Each AC: does the diff do it?
   - Each test condition: is there a test, and does it fail without the change?
   - Correctness: edge cases, errors, races, and null or empty input.
   - Security: permissions, input, secrets, and data that crosses a user.
   - Data: migrations, deletes, and anything that cannot be undone.
   - Simplicity: code that nothing needs, and a copy of code that already exists.
3. **Run it.** Re-run the command or test that proves each finding. Drop a finding that you cannot prove.
4. **Report.** Rank by severity. Each row: `file:line`, the bug, the fix. Add no praise and no advice outside the diff.

On your own branch, offer to fix each row. On someone else's PR, draft a reply for each row and post none until the user says so.

Done when each row is proved by a run, or the user has one line that says the diff is clean.
