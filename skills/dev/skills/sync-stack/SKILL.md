---
name: sync-stack
description: Rebase a stack of branches onto the latest default branch, run the checks, push it, and show one table of the base, the CI failures, and the open review threads of each PR. Use when the user says "sync the stack", "update the stack", or "look after my stack".
user-invocable: false
---

# Sync Stack

Bring each branch of the stack up to date with the default branch, and show what still needs the user. It uses `gh stack`. When the session has a skill for that tool, load it first. Never run `gh stack sync`, because it pushes before the checks. Post nothing.

1. **Read.** On the default branch, stop and say so. Run `git fetch origin` and `gh stack view --json`. Note the branch that is checked out now, and work on each branch that is not merged or queued.
   - On exit 2, run `gh pr list --state open --limit 200 --json number,headRefName,baseRefName,isCrossRepository`. Ignore a PR whose head is the default branch, and a PR from a fork, since neither is a layer of this stack. When the base of this branch's PR is the head of another open PR, or this branch is the base of one, the PRs form a chain that is not a stack. Show the chain, offer `gh stack link <PR numbers, bottom to top>` and then `gh stack checkout <PR>`, and stop. With no chain, run `/dev:sync-branch`, and stop here.
   - On any other error, show it, and stop.
   - Stop when a worktree of the stack has uncommitted work.
   - Stop when `git log --oneline --cherry-pick --right-only <branch>...origin/<branch>` shows a commit. The remote has work that the local branch lacks, and the push would delete it. The fetch updated the lease, so the lease does not protect it.
2. **Author.** The stack is the user's own when `gh api user` gives the author of each open PR, and the user wrote each commit that a branch adds to the branch below it. Compare the commit authors with `git config user.email`, and with the login in `gh pr view <n> --json author,commits`. Record the result for step 6.
3. **CI.** Read it now, since the push starts new runs. For each open PR, run `gh pr checks <n> --json name,bucket,link`, and read the log of each failure. Sort each one:
   - `main`: the default branch fails the same check with the same error, in its latest finished run or in a local run at `origin/<default branch>`.
   - `below`: a lower PR in the stack has the same failure.
   - `yours`: the change in this PR causes it.
   - `unknown`: none of these is proven. Give the reason.

   The same check name is not proof. Compare the errors.
4. **Rebase.** Run `gh stack rebase`. On exit 3, resolve each conflicted file. In a rebase, "ours" is the branch below and "theirs" is the user's commit. Read both sides and the commit messages that touched the hunk, and write one line of intent for each side. Then:
   - A lockfile: take the lower side, and run the install command.
   - A generated file: take either side, and run the command that makes it.
   - A simple hunk: the same change on both sides, a pure addition on one side, or a format or import change on one side. Resolve it, and keep both intents.
   - A complex hunk: both sides changed the same logic, one side renamed or moved code that the other edited, or one side deleted a file that the other edited. Stop. Show the versions, the intent of each side, the resolution that you advise with its reason, and the other option. Write the hunk after the user picks. When the user wants to stop, run `gh stack rebase --abort`, which restores every branch.

   Check that no conflict marker is left with `git diff --check`, run `git add <files>`, then `gh stack rebase --continue`. Repeat until it exits 0. Then record `git rev-parse origin/<branch>` for each branch of the stack, for step 6.
5. **Check.** On the top branch, run the checks that the plan's Context names, else the project's typecheck, lint, and tests for the changed packages. On a failure that is not `main`, find the lowest branch that fails, commit the fix there, and run `gh stack rebase --upstack`. Then run the checks again. Never skip, delete, or weaken a test. If a fix needs a decision, stop and ask.
6. **Push.** When the stack is the user's own, push with no stop. Else show each PR and commit that another person wrote, and wait for a yes. Right before the push, compare `git ls-remote origin <branch>` with the SHA from step 4 for each branch. On a difference, someone pushed since then, so stop and show the new commits. Never record the SHAs again to get past this, because each later fetch renews the lease and the push would delete those commits. Then run `gh stack push`. On a refusal from the remote, stop and show it. Never force-push another way.
7. **Table.** Go back to the branch from step 1. Give one row for each open PR, bottom to top. A branch with no PR gets a row with its name.

   | PR | Base | CI before the push | Open threads | Needs you |
   | --- | --- | --- | --- | --- |

   Link each failure, with its sort. Count the open threads with `gh api graphql` on `reviewThreads` and its `isResolved` field. In "Needs you", name each failure that is `yours` or `unknown`, each approval that the rebase dismissed, and the threads, which `/dev:resolve-feedback` handles. Below the table, give each conflict with its resolution, each fix commit, the checks run, and one line that says new CI runs started.

Done when each open branch holds the latest default branch, the checks pass, the push is on the remote, and the user has the table, or the user has the reason for the stop.
