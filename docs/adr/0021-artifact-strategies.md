# 0021 Artifact strategies

**Status:** Accepted, 2026-12-14. Open points are listed at the end.

## Context

Skills wrote specs, plans, and reports to `.ai/` in the repo, and git tracked it. The dev skills
also had three homes: the repo tracker, the work protocol, and local. A skill used the first home
that the instructions named, else local. Copies of `.ai/` in each worktree went out of date, and a
skill could fall back to a place that the user did not want.

## Decision

- An artifact strategy names the place for each doctype. `/write-to-file` owns it. Each other
  skill calls `/write-to-file` to write or find an artifact.
- There are three strategies:
  - `local`: `~/studio/.ai/<project>/<unit>/`. The path is the same on each machine.
  - `github`: the spec is the GitHub issue, and the plan is its `## Plan` section. Other doctypes
    go to the `local` place. This is the default that setup proposes for a personal repo.
  - `project`: the project says where each doctype goes, such as a vault folder or a tracker.
- A repo declares its strategy in a `### Artifacts` block under `## Agent skills`. With no
  declaration, the user's instructions apply, else `local`.
- A set strategy is rigid. A skill writes only to the place that it names. When it names no place,
  or the write fails, the skill stops and asks. It uses `local` only when the declaration allows
  local files.
- No skill writes to a `.ai/` folder in a repo. This repo removes its `.ai/` folder.

Options not chosen:

- Keep `.ai/` in the repo. Each worktree had its own copy, and the repo is public.
- Fall back to `local` when a strategy has no place. The user then finds files in a place that
  they did not choose.

## Open points

- The `github` strategy must match the flow of the user's companion app project. Check it there.
- An Obsidian vault strategy can replace `local`, because the vault syncs between machines.
- The place for doctypes that a GitHub issue cannot hold, such as reports and screenshots.
