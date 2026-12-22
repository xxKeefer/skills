---
name: sync-branch
description: Merge the latest default branch into a branch that is in no stack, resolve the conflicts, run the checks, and push. Use when the user says "pull latest main", "update the branch", "resolve conflicts and push", or "sync with main".
user-invocable: false
---

# Sync Branch

Bring the branch up to date with the default branch, and push it. Merge, never rebase, so that a pushed branch needs no force-push and each approval stays on its commits. Never force-push.

1. **Read.** Run `git fetch origin`. Get the branch, the default branch, `git status --porcelain`, and the open PR from `gh pr view`. If the tree has uncommitted work, stop and ask. Never run this on the default branch. If `gh stack view --json` shows the branch in a stack, or an open PR of this repo, other than one whose head is the default branch, is the base of its PR or is based on it, run `/dev:sync-stack`, and stop here.
2. **Merge.** Run `git merge origin/<default branch>`. With no conflict, go to step 4.
3. **Resolve.** For each conflicted file, read the base, the branch side, and the default-branch side, and the commit messages on each side that touched the hunk. Write one line of intent for each side. Then:
   - A lockfile: take the default branch's version, and run the install command.
   - A generated file: take either side, and run the command that makes it.
   - A simple hunk: the same change on both sides, a pure addition on one side, or a format or import change on one side. Resolve it, and keep both intents.
   - A complex hunk: both sides changed the same logic, one side renamed or moved code that the other edited, or one side deleted a file that the other edited. Stop. Show the three versions, the intent of each side, the resolution that you advise with its reason, and the other option. Write the hunk after the user picks.

   When a resolution renames or moves a symbol, resolve each conflicted file that uses it, and its test file, the same way. Check that no conflict marker is left with `git diff --check`, stage the files, and run `git commit --no-edit`.
4. **Check.** Run the checks that the plan's Context names, else the project's typecheck, lint, and tests for the changed packages. A check that fails because of code from the default branch, such as a renamed export, gets its fix in a new commit after the merge. Never skip, delete, or weaken a test. If a fix needs a decision, stop and ask.
5. **Push.** Run `git push`. If the branch is not the user's own, stop and ask before the push.
6. **Report.** Give the commits merged in, each conflict with its resolution and whether the user picked it, each fix commit, the checks run, and the PR link.

Done when the branch holds the latest default branch, the checks pass, and the push is on the remote, or the user has the open conflict.
