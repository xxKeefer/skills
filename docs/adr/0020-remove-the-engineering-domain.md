# 0020 Remove the `engineering` domain

**Status:** Accepted, 2026-12-14.

## Context

The `dev` domain does the same work as `engineering`, from idea to PR, with fewer and shorter
skills. The user stopped using `engineering`, and turned it off in their settings. Its 99 skills
call each other, read shared files at the domain root, and share names with `dev` skills.

## Decision

- Delete `skills/engineering` and its marketplace entry in one commit. Git history is the archive.
- Move `tidy-up` and `why` to `dev` first, and copy `verify` with its script.
- Rewrite each live file that named an `engineering` skill to name a `dev` skill, or remove the line.

Options not chosen:

- Move each skill to `deprecated` (ADR 0017). The skills call each other and read files at the
  domain root, so each move breaks a caller, and 99 moves give no warning period that the user needs.

## Consequences

- A machine with `"engineering@xxkeefer-skills"` in `enabledPlugins` must delete that line, or
  Claude Code reports a missing plugin.
- To get a skill back, restore it from the commit before this one.
- Earlier ADRs keep their `engineering` references as history.
