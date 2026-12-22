---
name: sync-main
description: Bring a branch or a whole stack up to date with the default branch. Picks sync-branch or sync-stack.
argument-hint: "[branch]"
disable-model-invocation: true
---

# Sync Main

Pick the skill that fits the branch, and run it with the Skill tool. Change nothing here, and do not ask which one to run.

1. **Branch.** With an argument, work in the worktree that holds that branch, else run `git switch <branch>`. On the default branch, stop and say so.
2. **Route.** Run `gh stack view --json`.

   | Result | Do |
   | --- | --- |
   | Exit 0, and a branch has `isCurrent: true` | Run `/dev:sync-stack` |
   | Exit 0 with no `isCurrent: true`, exit 2, or no `gh stack` on this machine | Check for a chain in step 3 |
   | Any other error | Show it, and stop |

3. **Chain.** Run `gh pr list --state open --limit 200 --json number,headRefName,baseRefName,isCrossRepository`. Ignore a PR whose head is the default branch, and a PR from a fork, since neither is a layer of this stack. When the base of this branch's PR is the head of another open PR, or this branch is the base of one, run `/dev:sync-stack`. Else, or when the repo has no code host, run `/dev:sync-branch`.

Done when the skill that you picked is done, or the user has the reason for the stop.
