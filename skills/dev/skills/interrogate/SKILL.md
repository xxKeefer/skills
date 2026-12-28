---
name: interrogate
description: Send adversaries to break a change, re-run each finding, and report only the findings that a run proves. Applies no fix.
argument-hint: "[plan location | branch]"
---

# Interrogate

1. **Frame.** The scope is the diff of the branch against its base, plus the working tree. The base is the one that the caller names, else `baseRefName` from `gh pr view --json baseRefName`, else the plan's base, else the default branch. Compare against `origin/<base>` after a fetch. Print the base and the count of changed files before you start a subagent. Write the intent in one to three sentences, from the plan's goal and ACs, the commits, and the PR body. If the intent is unclear, ask. Record the head SHA.
2. **Fan out.** Start one adversary for each model that the user's instructions give a panel, else two on the session model. Give each its own worktree: `git worktree add --detach /tmp/interrogate-<n> <head SHA>`, then copy in the uncommitted changes with `git diff HEAD --binary | git -C <worktree> apply --allow-empty`. Start them all in one message, in the background, each with the scope, the intent, its worktree, and this brief:

   > Break this change. Work only in your worktree. Prove each finding with a run against the real code: a failing test, or a repro script that exits non-zero when the bug is present. Report only what you ran. Style, naming, and future risks are not findings. No findings is a valid result. Return a JSON list of `{"title", "command", "evidence", "intent"}`: the exact command from the worktree root, one output line that shows the failure, and how it breaks the intent.

3. **Re-run.** Run each finding's command yourself, in its adversary's worktree. Keep it only if it exits non-zero and its output holds the evidence line. Drop each other one with its reason: no command, passed, or no evidence.
4. **Check intent.** Drop a kept finding that tests behaviour outside the scope, or that the intent allows. Merge findings with one root cause, and name each adversary that found it.
5. **Report.** Write for the reader by [`PLAIN.md`](../../PLAIN.md). Read it before you write. For each proven finding: the title, the command, the lines of output around the evidence, and how it breaks the intent. Then a count of dropped findings for each adversary, with the reasons. Apply no fix. Each finding goes to `fix`.
6. **Clean up.** Remove each adversary worktree with `git worktree remove --force`.

Done when each kept finding is proven by your own re-run, the user or the caller has the report, and no adversary worktree is left.
