---
name: claim
description: >
  Find or create the worktree for a ticket key, a PR, or a branch, then record the branch and the
  worktree in the plan for that work. Needs worktrunk (`wt`). Use when the user says "claim" or
  asks which worktree holds a ticket, or when another skill needs a worktree before work starts.
argument-hint: "<ticket key | PR number or URL | branch>"
---

# Claim

Answer one question before work starts: which worktree holds this work? Find the worktree, create
it when none exists, and stop when another session may hold it.

## Step 1: Read the input

1. Check that `wt` runs and that the current folder is in a git repo. If a check fails, stop and
   say which one.
2. Read the argument:
   - A ticket key, such as `PROJ-123`: that is the key.
   - A PR number or URL: get its branch with `gh pr view <pr> --json headRefName`.
   - A branch: that is the branch.
3. For a PR or a branch, the key is the ticket key in the branch name. If the name has no ticket
   key, the key is the branch name.
4. Fetch from the remote, so that Step 2 sees its branches.

**Done when:** you have the key, and the branch for a PR or a branch input.

## Step 2: Find the worktree

Run `wt list --format=json --branches --remotes`. A remote row has `kind` `branch`, and its
`branch` starts with `<remote>/`. Drop that prefix before you give the name to `wt`, and count a
local branch and its remote copy as one branch.

A row matches when its `branch` is the input branch. With only a key, a row matches when its
`branch` holds the key in any case, with no digit after it.

**The stack.** When `gh stack` runs and the input gives a branch, run `gh stack view --json` in
each worktree `path`. A worktree holds the branch's stack when both its `currentBranch` and the
input branch are in `branches[].name`. The worktree on the `trunk` also returns the stack, but it
does not hold it.

Use the first line of this table that fits the matching rows:

| Matching rows | Do |
| --- | --- |
| A worktree with `is_current` true that matches, or that holds the branch's stack | Continue there, with `gh stack checkout <branch>` for a stack. Its marker is this session's own. |
| Two or more worktrees, or two or more branches and no worktree | List them with their paths and markers. Continue with the one that the user picks. |
| One worktree, or a worktree that holds the branch's stack, whose `symbols` hold 🤖 or 💬 | Ask about the marker (below). |
| One worktree | Continue there. |
| A worktree that holds the branch's stack | Run `gh stack checkout <branch>` there. |
| One branch | Run `wt switch <branch> --no-cd`. |
| None, for a PR | Run `wt switch pr:<number> --no-cd`. |
| None | Create the branch and its worktree (below). |

**The marker.** The worktrunk plugin for Claude Code sets 🤖 while a session works in a worktree,
and 💬 while the session waits for its user. A session that crashed leaves its marker. Show the
worktree's `path` and `symbols`, then ask whether a session is live there. Continue there only when
the user says that no session is live. Otherwise stop.

**Create.**

1. Name the branch with the git conventions that the repo or the user's guidance names. If the name
   needs the ticket's type or title, read the ticket with `/look-up`. With no convention, use the
   key. For a branch input, use that branch.
2. Run `wt switch --create <branch> --base <remote>/<default> --no-cd`. When the caller names the
   branch of a ticket below this one, use that branch as the base.
3. If `wt` says that a project hook needs approval, stop. Show the commands that it lists, and ask
   the user to approve them with `! wt hook approvals add`. Then claim again. Leave out `--yes`,
   because it runs repo commands that the user has not read.

Get the path of a new worktree from `wt list --format=json`.

**The refusal.** `wt switch` can refuse because another branch has a worktree at the expected
path. Use that worktree: ask about its marker, then run
`gh stack checkout <branch>` there for a stack branch. Else run `git switch <branch>` for an
existing branch, or `git switch --create <branch> <remote>/<default>` for a new one.

**The sync.** Skip it for a PR input, because each PR caller syncs in its own step. When a ticket
key or branch input is in a stack, run
`git rev-list --left-right --count <branch>...<remote>/<branch>`. When a count is above 0, run
`gh stack sync` in the worktree before work starts. The sync can force-push. When
`gh pr view <number> --json author` names another person for an open PR in the stack, ask first.

**Done when:** you have one worktree path on the branch, synced when it is in a stack, or you
stopped and asked.

## Step 3: Record the claim in the plan

1. Find the plan folder the way `/write-to-file` picks it: the folder that the user's
   instructions name for plans, else `.ai/` in the parent folder of
   `git rev-parse --path-format=absolute --git-common-dir`.
2. Find the plan files in that folder and its subfolders whose name holds the key. If no name
   holds it, find the plan files whose text holds it. A plan file has a name that starts with
   `plan_` or `handoff_`, or a YAML header with `doctype: plan`. Skip each other file, such as a
   map, a findings doc, or a report.
   - No file: go to Step 4. The calling skill writes the plan.
   - Two or more files: ask which one.
3. If the file has no YAML header, ask `/write-to-file` to migrate it to the plan layout.
4. Set `worktree: <path>` and `branch: <branch>` in the file's YAML header. Replace a value that
   is there. Change no other line. `/do-next` reads these keys to check the branch.

**Done when:** the plan header holds the keys for this claim, or no plan names the key.

## Step 4: Return

Return the worktree path, the branch, the plan path or `none`, and whether the worktree is new.
A caller that writes a new plan puts the Step 3 keys in its header.

With no calling skill, tell the user to start the next session in the worktree. If a plan
exists, give the command for that session: `/do-next @<plan path>`.

**Done when:** the caller or the user has the worktree path, the branch, and the plan path or
`none`.
