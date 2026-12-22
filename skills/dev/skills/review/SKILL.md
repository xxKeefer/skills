---
name: review
description: Find the bugs, defects, and breaks from the repo's conventions in a branch or PR, on six axes, with proof for each finding.
argument-hint: "[PR number | URL | branch] [axis]"
disable-model-invocation: true
---

# Review

Find problems. Do not improve the code: `refine` does that. A finding is a bug, a defect, or a break from a rule that the repo or the user states.

| Axis | Finds | Runs when | Proof |
| --- | --- | --- | --- |
| **Intent** | an AC that the diff does not do, a behaviour change with no AC, a test that passes when its feature breaks, a PR claim that no test backs | a plan, spec, or ticket exists | the AC letter and the diff line, or a test that still passes with the change reverted |
| **Correctness** | wrong conditions, off-by-one, a crash on a reachable input, a missed case, a race or stale async state, a swallowed error, a duplicate write on retry, a script that fails silently | always | a command that exits non-zero when the bug is present |
| **Security** | a missing auth or permission check, unsafe input into HTML, a URL, a query, or a shell, a secret, data that crosses a user or a tenant, script injection in CI | the diff touches auth, input, HTML, URLs, storage, secrets, or CI | a command, or the path from the input to where it is used |
| **Production** | work outside the flag that should guard it, a break in an API contract (path, DTO, status, enum) or its callers, a migration or delete with no way back, a cost that grows with the input | the diff touches API calls, schemas, routes, config, flags, migrations, or a hot path | a command, or the caller and the contract line that disagree |
| **Experience** | accessibility (semantics, names, focus, keyboard), a design-system break, hard-coded or wrong i18n, wrong copy case, form behaviour (Enter, Escape, bounds, lost input), a chart with empty or extreme data | the diff changes what a user sees or types | a command or a driven page, or the rule and the line |
| **Conventions** | a break from the repo's rules, ADRs, or glossary, the tracking plan (an event that is not needed, missing, or misnamed), names, comments, casts, test style | always | the rule's `file:line` and the diff line that breaks it |

1. **Diff.** A PR number or URL: `gh pr diff` and `gh pr view`. A branch, or nothing: the diff of the branch against its base, plus the working tree. The base is the one that the caller names, else `baseRefName` from `gh pr view --json baseRefName`, else the plan's base, else the default branch. Compare against `origin/<base>` after a fetch. Print the base and the count of changed files before you start a subagent. Write the diff once to a temp file. Sort each changed file as change, update, or cleanup. An update file holds only mechanical edits: imports, renames, moves, or tool output. Give the axis subagents the change and cleanup files in full, and the update files as a list with the check that proves them, such as the type checker. When the PR is in a stack, also read the diffs of the PRs above it, and code that one of them uses is not unused. Read the plan, spec, or ticket if one exists, and every doc that it links, such as a design section. Its ACs and the linked design set the scope for every axis. The code is the user's own only when every commit on the branch is by the current git user.
2. **Rules.** Read the repo's `CLAUDE.md` and `AGENTS.md` and each doc that they name, the ADRs, `CONTEXT.md`, the lint config, each note in `docs/agents/personas/`, and, only on the user's own code, the user's rules and memories that load for the changed paths. On someone else's code, use only the repo's rules. Give each rule to one axis. Skip a rule that lint or CI already enforces. A rule that the repo or the user states wins over an axis default.
3. **Fan out.** Start one fresh subagent for each axis whose "Runs when" holds, all in one message. Under 500 changed lines, start one subagent that holds every axis. With a named axis, start only that one. Each gets its row, the diff file, the ACs and the linked docs, its rules, read access, and this brief:

   > Find problems on your axis only. Read the code around the diff, not only the changed lines. When the answer is in code that you can reach, such as the handler behind an endpoint or another repo on this machine, trace it there. Never leave a question for the author that the code can answer. For each problem, give `file:line`, the problem, the fix, its proof as your row says, and the one assumption that makes the finding wrong if it is false. Run each command that you give, and make it exit non-zero when the problem is present. A preference that no rule states is not a finding. Each finding names the AC that it protects, or a defect in code that the diff changes. Behaviour that no AC asks for is a question for the author, not a finding. No findings is a valid result.

4. **Prove.** A caller can pass candidate findings, such as earlier review comments. Prove each one as a subagent finding. Run each finding's command yourself. Keep it only if it exits non-zero and shows the problem. For a cited rule, read the rule and the diff line, and keep it only if both say what the finding claims. Drop each other finding, and count the drops for each axis. Merge findings with one cause onto the axis that fits it best.
5. **Report.** Intent findings first, then by cost: a wrong result or lost data, a security hole, a production break, then a break from a convention. Each row: axis, `file:line`, problem, fix, proof, and "Wrong if": the assumption from the subagent. Then each axis that ran, each one skipped with its reason, and the drops. Add no praise and no advice outside the diff.
6. **Hand over.** On the user's own branch, run `/dev:fix` on each finding, and commit. On someone else's code, fix nothing, and return each row as a draft comment.

Never change, drop, or reword a spec AC. If one looks wrong, ask the user.

Done when each finding is proven by your own run or read, and the user or the caller has the report, or one line that says the diff is clean.
