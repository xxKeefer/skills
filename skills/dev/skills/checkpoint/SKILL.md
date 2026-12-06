---
name: checkpoint
description: Stop at a safe point, write the resume note into the plan, and make one wip commit, so a fresh session can continue.
argument-hint: "[plan location]"
---

# Checkpoint

Push nothing, and open no PR.

1. **Find the plan.** Use the plan location, else the plan for the current branch. With no plan, write one where `plan` would put it: the goal, each step that is done or open with its `Done:` line, and Progress.
2. **Safe point.** Finish the edit that you are in, or back it out. Leave no half-made edit.
3. **Progress.** Edit the plan in place, and keep its headings. Tick each step that is done. Under Progress, write the part that is open, the files it touches, the next action, and each choice that you made with no user, with its reason. Fix each line that no longer matches the code. Point to commits and docs by name, and do not copy them. Write no secret.
4. **Commit.** Stage every change, the plan too. Make one commit: `wip: <step> <one-line state>`, in the repo's commit format. Keep the hooks on.
5. **Check.** Run `git status --porcelain`. If it prints a line, fix the cause and commit again.

Write for a fresh agent that has none of this session.

Done when the tree is clean, and the user has the commit SHA and the command to continue: `/dev:run <plan location>`, or `/dev:build <plan location>`.
