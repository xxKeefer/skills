# 0019 Gaps close in the branch

**Status:** Accepted, 2026-12-03. Replaces the `reason needed` gate of ADR 0011.

## Context

`/create-pr` wrote a Gaps line and a Follow-ups block into each PR body. A reviewer then had to
judge each gap and each follow-up, so the PR carried unfinished work as text. When an agent found
a gap, it offered to change the ACs or to move the work to a follow-up ticket as options. The user
then had to refuse those options, one at a time.

## Decision

- The ACs are fixed. No skill or persona offers to drop, reword, weaken, or add an AC.
- A gap closes in the branch: an unmet AC gets the work, and a planned condition gets its test. No
  skill offers a follow-up ticket, a later PR, or Not testing as the place for a gap.
- The PR body has no Gaps line and no Follow-ups block. `/create-pr` stops at its gate on a
  planned condition with no test, and gives the fix.
- The plan keeps its Follow-ups section, for work outside the ticket's goal only.

Options not chosen:

- Keep the Gaps line with a reason for each gap. The PR then still asks a reviewer to accept
  unfinished work.

## Consequences

- `persona-ac-check` recommends only `update PR` or `update PR description`.
- `persona-tests` flags a planned condition with no test, with the test as the fix.
- A `D` entry in `/build` has no option that changes an AC or defers the work.
