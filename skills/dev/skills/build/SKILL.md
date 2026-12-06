---
name: build
description: Run a plan test-first, then loop test and review until the branch is ready.
argument-hint: "[plan location]"
disable-model-invocation: true
---

# Build

Run the plan with no input from the user. Never push. Never change, drop, or reword a spec AC. If one looks wrong, ask the user.

1. **Pre-flight.** Read the plan. Check that the current branch is the plan's branch. If the tree has uncommitted work, stop and ask. Never build on the default branch.
2. **Steps.** For each open step, in order, start a fresh subagent that reads only the plan and the code. It writes a failing test, sees it fail, writes the code, and sees the test pass. It makes one commit, ticks the step, and notes the commit in Progress. A step that needs a decision from the user means the spec or the plan left a gap. Record it under Pending Decisions, marked `spec` or `plan`, and go on with the steps that do not depend on it.
3. **Test.** Run the checks that the plan's Context names, else the project's full checks. Fix each failure at its cause. Never skip, delete, or weaken a test.
4. **Review.** Start a fresh subagent with only the diff and the ACs. It reports bugs, missing tests for a condition, and an AC with no proof. Fix each finding that has a fix. Record each one that has none as a gap, marked `spec` or `plan`.
5. **Loop.** If step 4 changed behaviour, run steps 3 and 4 again. Stop when a round changes nothing, or after three rounds.
6. **QA list.** Write the manual checks that no test covers, one line each, with the AC letter.

Done when every step is ticked or blocked, the checks pass, and the user has the QA list and each recorded gap, marked `spec` or `plan`.
