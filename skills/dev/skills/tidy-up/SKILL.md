---
name: tidy-up
description: Delete the local state of finished work in one repo, and fix the lines in open plans that the finished work made stale.
argument-hint: "[repo path]"
---

# Tidy Up

A closed ticket or a merged PR leaves state behind: plans, reports, worktrees, branches, remote-tracking refs, and stack records. Delete or fix only what you can tie to finished work. The repo is the argument, else the current repo.

1. **List.** In one batch, list each file in the working-file folder that the repo's or the user's instructions name for this repo. Run `git worktree list`, `git branch -vv`, `git remote prune origin --dry-run`, and `git branch --merged <default branch>`. List the local stack records if the repo uses a stack tool. For each item, get its size, its dirty state, its last commit date or file time, and its PR state from the code host.
2. **Tie.** Read the ticket key or the PR from the file name, the branch name, or the `ticket` key of the plan header. Read the state of each key from the tracker that the instructions name. Give each item one action and a reason:

   | Item | Action |
   | --- | --- |
   | A file for a closed ticket or a merged PR | delete |
   | A report index that lists missing files | rewrite it with the files that exist, or delete it when none exist |
   | A remote-tracking ref that `prune --dry-run` lists | delete |
   | A clean worktree, or a branch, whose work merged | delete |
   | A stack record that names a gone or merged branch | delete the local record only |
   | An open plan that names finished work as current, such as a stack order or a base branch | fix the line |
   | An item with uncommitted changes or unpushed commits | keep, and name it |
   | An item that you cannot tie to work | keep, and name it |

3. **Ask.** Show one numbered table: item, work, size, merged, dirty, PR state, last used, action, reason. Write `-` where a column does not apply. Change nothing yet. Ask the user to pick rows by number, `all`, or `none`. `all` picks each row whose action is not keep. A pick of `none` ends the skill.
4. **Apply.** Apply only the picked rows. Use `git worktree remove` without `--force`, and `git branch -d`, not `-D`. On a refusal, keep the item and name it. Touch nothing on the remote.

Done when the user has three lists: what you deleted, what you fixed, and what you kept, with the reason for each kept item.
