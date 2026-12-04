---
name: ship
description: Check that the branch is ready, then open a draft PR.
argument-hint: "[plan location]"
disable-model-invocation: true
---

# Ship

1. **Check.** Mark each item pass or fail:
   - Plan: every build step is ticked, and Pending Decisions is empty.
   - Tests: run the project's full checks on the branch head.
   - Review: someone reviewed this head, and no top-severity row is open.
   - ACs: read each AC against the full diff. Each one holds, and each behaviour change maps to an AC.
   - Stack: if the branch is in a stack, each lower branch matches its remote.
   - Constraints: if `CONSTRAINTS.md` exists, its commands pass.
   - Tree: no uncommitted files.
2. **Decide.** Any fail is a no-go. Show each failed item and what fixes it. Then stop.
3. **Open.** On go, push the branch and open a draft PR with `gh`. The body has the summary, the why, the ACs, how it was tested, and `Closes #<n>` for the ticket. Write it for a reader who has not seen the ticket.
4. **Land.** Mark the PR ready and merge only after the user says so. Then watch the checks and the default branch run, and show any failure.

Done when the user has the go or no-go, and the PR link on a go.
