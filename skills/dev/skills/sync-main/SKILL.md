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
   | Exit 0, and a branch has `isCurrent: true` | Update the stack with the stack tool that the user's instructions name |
   | Exit 0 with no `isCurrent: true`, exit 2, or no `gh stack` on this machine | Run `/dev:sync-branch` |
   | Any other error | Show it, and stop |

Done when the skill that you picked is done, or the user has the reason for the stop.
