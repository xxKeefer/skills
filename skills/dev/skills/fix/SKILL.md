---
name: fix
description: Fix a broken behaviour test-first. Runs diagnose when the cause is unclear.
argument-hint: "[bug description | QA failure | failing test]"
---

# Fix

1. **Read.** Take the bug from the description, the QA failure, or the failing test. Read the code it points at. If the cause is still unclear, run `/dev:diagnose` and take its cause.
2. **Test first.** Write a test that fails for the reason in the bug, at the cheapest level that shows it. Run it and see it fail. A test that fails for another reason does not count.
3. **Fix.** Make the smallest change that turns it green. Run the project's full checks. Never skip, delete, or loosen a test to get green.
4. **See it.** For a bug that a user can see, run `/dev:verify` with the bug's steps. On `no driver`, repeat the steps in the browser that the user's instructions name. Look at the empty state and the states next to it too. When the bug is still there, go back to step 2. With no app to run, say so. Never call a green test proof that the user's bug is gone.
5. **Neighbours.** Search for a copy of the same fault. Fix each one the same way, test first, and ask about any you cannot fix.
6. **Commit.** One commit for the fix and its test. Never push.

Done when the new test went red then green, the full checks pass, a visible fix was seen in the app or you said why not, and the user has the commit. Never change, drop, or reword a spec AC. If one looks wrong, ask the user.
