---
name: verify
description: Find the verification drivers for a diff, run each one against the live app, and return the evidence paths, or `no driver`.
argument-hint: "[base ref]"
---

# Verify

A driver is a skill that runs one app the way a user does. This skill finds the drivers for a diff, runs them, and returns what they saw. Each driver holds its own steps. `$SKILL_DIR` is this skill's base directory. Adapted from pstack `verify`.

1. **Base.** The base is the one that the caller names, else `baseRefName` from `gh pr view --json baseRefName`, else the plan's base, else the default branch. Compare against `origin/<base>` after a fetch. Print the base and the count of changed files before you start a subagent.
2. **Find.** Run `python3 $SKILL_DIR/scripts/find_drivers.py --repo <repo root> --base <base>`. It reads the repo name from `git remote get-url origin`, takes the diff from the merge base plus the working tree, and prints one driver path per line.
   - A `no app-paths: <path>` or `no repo: <path>` line on stderr names a driver that cannot match. Tell the user, and keep going.
   - When the output is `no driver`, return `no driver` and stop. Write no driver here. When a plan exists, write `no driver` in its Progress.
3. **Run.** For each driver, read its `SKILL.md` and follow it: Launch, Doctor, Drive, Evidence, Cleanup. Give it the diff paths and what the caller wants to see. Run independent drivers in parallel, each in a subagent at the `verifier` role that the user's instructions name, else the session model. A failure at Launch or Doctor is a result. Do not skip the driver.
4. **Return.** Give one line for each driver: its path, `pass`, `fail`, or `blocked`, and its evidence path. Add one sentence on what the evidence shows about the change. Write no other file.

A run passes only when a driver saw the change work in the live app.

Done when the return names each driver, its result, and its evidence path, or says `no driver`.
