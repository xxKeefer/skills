---
doctype: plan
ticket: none
worktree: /Users/danielkeefer/studio/code/xxkeefer-skills.feat-mob-review-lane-merge
branch: feat/mob-review-lane-merge
status: approved
goal: Rebuild the /mob-review panel on the overbridge design, with lane stats, merged lanes, frontmatter guards, addenda, merge triage, a computed PR size, and UI copy rules.
spec: .ai/spec_mob-review-lane-merge.md
---

# Plan: mob-review panel rebuild on the overbridge design

## Goal

Rebuild `/mob-review` on the overbridge design: lane stats first, then a computed PR size and a guard script, then about 20 merged lanes, then addenda and merge triage, then a replay against past runs.

- Scope: SPLIT, path 1. The user picked one branch and one PR. The five slices are the five phases, in order.
- Estimate: 8 points. 15 ACs, 25 persona lanes merge into 8, `persona-pr-size` goes, and about 380 persona cross-references change.
- Precedent: the `write-to-file` check scripts (`check_spec.py` with `check_spec.spec.py` under `$SKILL_DIR/scripts/`) for the two new scripts. The `references/` split of `persona-form-behaviour` for the merged lanes. No shared part to extract first.
- Subtraction line: adds about 400 source lines (`panel.py`, `lane_stats.py`, the 8 merged `SKILL.md` heads) and about 450 test lines. Deletes about 1,100 lines: `persona-pr-size`, the Guard column of `PANEL.md`, and the Guard, Scope, Severity, and Output sections that 25 lanes repeat. The rule text of the 25 old lanes moves, and is not deleted.

## Spec

`.ai/spec_mob-review-lane-merge.md`. This plan builds all of it.

## Acceptance criteria

- [x] **A.** Run the stats on the existing review reports → a table gives runs, findings, kept findings, and kept rate for each persona.
- [x] **B.** Read the stats before the merge → each merge or deletion that the stats contradict is dropped or recorded with its reason in the plan.
- [x] **C.** List the persona folders after the merge → the panel has about 20 lanes, and each old lane's rules exist as a section or a reference file of its new lane.
- [x] **D.** Measure each persona `SKILL.md` → none is over 10 KB.
- [x] **E.** Read `PANEL.md` → it holds no guard condition. Each guard lives only in its persona's frontmatter.
- [x] **F.** Run the guard script on a changed-file list and a patch → it prints the lanes to launch with their models, the judge lanes, and each skipped lane with its reason.
- [x] **G.** Run the guard script's tests → they pass, and each frontmatter key has a test.
- [x] **H.** Replay the diffs of past review reports through the new panel → it spawns fewer subagents, and every change-requested finding of the old run is still found or is recorded as a known loss.
- [x] **I.** Add `docs/agents/personas/<lane>.md` with `extends: <lane>` to a repo, and run the panel → the lane's brief names the addendum, and no subagent runs for the addendum alone.
- [x] **J.** Run the panel on a diff with a minor performance cost → the report drops the finding.
- [x] **K.** Run the panel on a change-requested finding with no production failure behind it → the report shows it as a nit.
- [x] **L.** Run the panel on a diff over the size limit → Step 1 reports the line count and a split proposal, and no pr-size subagent runs.
- [x] **M.** Run `persona-ui` on a diff that adds an error message with no recovery step → it raises a finding.
- [x] **N.** Run `/sad-path`, `/self-improve`, `/update-personas`, and `/visualise-pr` after the merge → each one resolves every persona path that it reads.
- [x] **O.** Commit the change → the pre-commit scrub passes, and no shipped persona names employer code.

## Context

From the spec, Intent:

- Outcome: rebuild `/mob-review` on the overbridge design: lane stats, about 20 merged lanes, frontmatter guards applied by a script, per-lane addenda, merge triage, PR size as a line count, and UI copy rules.
- User: the repo owner, on their own branches and on the work PRs they review.
- Why now: the upstream panel that this one copied cut its narrow lanes to 16 broad lanes from its run counts. This panel still has the old narrow-lane design.
- Success: stats show runs and kept findings for each lane. On a replay of past review diffs, the merged panel spawns fewer subagents and keeps the same change-requested findings. `PANEL.md` holds no second copy of a guard.
- Constraint: the shipped personas name no employer code. Each merged persona `SKILL.md` stays under 10 KB, with the old lanes in reference files that load only when their hunks match. `/sad-path`, `/self-improve`, `/update-personas`, and `/visualise-pr` keep working.

From the spec, Decisions:

- Stats come first, from the JSON `runs` block of the existing `review_*.html` reports, with no new logging.
- The stats can cancel a merge or a deletion: a lane with few runs and a high kept-finding rate stays.
- The merge map: readability (comments, naming, typing), structure (code-quality, architecture, best-practice), failure-paths (error-handling, async-state, resilience), tests (test-design, test-quality, vitest), ui (a11y, design-system, i18n), ui-input (form-behaviour, text-input, value-display, url-state, file-upload), performance (vue-reactivity, tanstack, bundle-size), integration-test (integration-test, browser-e2e). Each old lane keeps its rules as a section or a reference file.
- These lanes stay as they are: security, production-protector, ac-check, skills, shell, github-actions, api-spec, api-integrity, analytics, charts, decisions-log, correctness.
- Guards and models move to persona frontmatter (`guard-files`, `judge-hunks`, `panel-model`). A Python script under `$SKILL_DIR`, written test-first, applies them.
- A judge lane gets a quick grep by the orchestrator, and launches when in doubt. The persona's own guard is the last check.
- A repo keeps its addenda in `docs/agents/personas/<lane>.md`, with `extends: <lane>` in the frontmatter.
- An addendum never runs alone, and its rules win over the persona's on a conflict.
- PR size becomes a changed-line count in Step 1. The "unrelated concerns" judgement becomes one line of the report.
- The UI copy rules join `persona-ui` as a generic section. House style goes in an addendum.

From the spec, Out of scope: the overbridge workspace features (agent gate, hold mode), and calibration that edits personas by itself.

Planning decisions and assumptions:

- The data: 15 `review_*.html` reports on this machine hold 21 panel runs. Each panel run has a coverage table (`Persona`, `CR`, `Nit`, `Future`, `Status`). A run is a row whose status starts with `ran`. Findings are `CR + Nit + Future`. Kept findings are the `CR` count plus each row whose `result` cell says applied or posted. The sample is small, so step 1 reports the count of runs beside each rate.
- Rule numbers: a merged lane keeps each old rule number with its old lane as a prefix, such as `naming 3`. The no-renumber rule in `skills/engineering/CLAUDE.md` holds, because findings and the calibration backlog cite the old numbers.
- "Models" in AC F: `panel-model` holds the role (`reviewer` or `mechanical reviewer`). The script prints the role. The orchestrator maps the role to a model through the `models` table of `~/.claude/AGENTS.md`, as Step 3 does now. This keeps machine-specific model names out of the shipped personas.
- The PR size limit stays at about 400 changed lines, with lockfiles, generated files, and snapshots left out, as the current `persona-pr-size` guard says.
- Version: the engineering plugin takes a major bump, because 26 `persona-*` skills that a user can start by name are removed.
- Hotspot: `mob-review/SKILL.md` has 11 fix commits. Its rows rate one step higher.
- Approval: the user approved the plan on 2026-12-02.

Stats check of the merge map (step 1.2). The stats cancel no merge and no deletion. The test: a lane stays apart when it has 10 runs or fewer, 3 findings or more, and a kept rate of 75% or more. The median lane has about 17 runs. A rate on fewer than 3 findings is not evidence. A kept rate is a lower bound, because a status such as `ran, fixed` gives no count. For each merge group:

- readability: comments (35 runs, 78%) has a high rate but many runs, so it merges. Naming (0%) and typing (5%) support the merge.
- structure: code-quality (12%), architecture (12%), and best-practice (1 finding in 21 runs) support the merge.
- failure-paths: async-state (20 runs, 11 of 11 kept) is the nearest case. It has more runs than the median lane, so it merges. Step 3.3 keeps its rules in the `SKILL.md` body, not in a reference file, so that each failure-paths run reads them. Resilience (9 runs, 2 of 4) and error-handling (20%) are not high.
- tests: test-design (20%), test-quality (50%), and vitest (0%) support the merge.
- ui: a11y, design-system, and i18n all keep 0%.
- ui-input: form-behaviour (9 runs, 1 of 1 kept) has a rate on 1 finding only, so it merges. Url-state (33%), value-display (0%), and text-input (0%) support the merge. File-upload has no runs.
- performance: vue-reactivity (27 runs, 2 of 3) has many runs and too few findings. Tanstack (0%) and bundle-size (no findings) support the merge.
- integration-test: integration-test and browser-e2e have no runs, so the stats give no evidence against the merge.
- pr-size deletion: 11 runs, 2 findings, none kept. The deletion stands.

Production gate: none. The marketplace loads this repo in place, so the change goes live at the next session start after the merge to `main`. This is safe because `/mob-review` is the only caller of the personas, step 5.1 replays real diffs before the push, and a revert of the merge commit restores the old panel.

Commit convention: `feat(engineering): <change>`, one commit per step. No Claude attribution line, because the commit-msg hook blocks it.

Design note (the seam between `/mob-review` and the personas):

- Interface: `python3 $SKILL_DIR/scripts/panel.py <files.txt> <diff.patch> [--repo <path>]`. It prints one line per lane: `launch <lane> <role> [addendum <path>]`, `judge <lane> <role> <matched pattern>`, or `skip <lane> <reason>`, then one line `size: <n> changed lines`, with `over limit` when the count is over the limit.
- Frontmatter: `guard-files` is a list of globs, where a leading `!` excludes. `judge-hunks` is a regex that the script runs on added and removed lines only. `panel-model` is a role. A lane with no `guard-files` is a judge lane for every diff.
- Dependencies: the Python standard library only. The frontmatter parser reads flat keys and one-level lists, like `check_spec.py`.
- Rejected: guards in `PANEL.md` (two copies drift), a YAML library (a new install for every user), and model names in frontmatter (the models table is per machine).

## Test approach

### Risks

| AC | Behaviour | Risk | Why |
| --- | --- | --- | --- |
| A | stats table per persona | M | new parser over hand-written report JSON. Developer tool, but it decides the merges |
| B | stats veto a merge | L | an agent reads the table and records the result in this plan |
| C | 20 lanes, each old rule kept | H | a dropped rule is a silent miss. 25 lanes move at once |
| D | each `SKILL.md` at or under 10 KB | M | easy to measure, easy to break in a later edit |
| E | no guard in `PANEL.md` | L | one deletion, checked by a test |
| F | guard script picks the lanes | H | new code with many branches. A wrong skip hides a whole lane with no signal |
| G | each frontmatter key has a test | M | the script is the only reader of the keys |
| H | replay keeps the CR findings | H | the main success measure of the spec. Needs live panel runs |
| I | addendum joins its lane brief | M | new file contract with other repos. An orphan addendum must never launch |
| J | minor performance cost dropped | M | a triage rule in `mob-review/SKILL.md`, a hotspot |
| K | CR with no production failure becomes a nit | M | a triage rule in a hotspot file. It can demote a real defect |
| L | Step 1 line count replaces the pr-size lane | M | a boundary at the limit. Lockfiles must not count |
| M | `persona-ui` flags an error with no recovery step | L | one new generic rule |
| N | callers resolve every persona path | H | four skills link persona files by path. A broken link fails with no error |
| O | the scrub passes | M | 25 lanes of moved text, any line of which can carry an employer name |

### Conditions

| ID | AC | Condition | Technique | Level | Planned test |
| --- | --- | --- | --- | --- | --- |
| C1 | A | a report with two panel runs gives runs and findings per persona, and skips non-panel runs | EP | Unit | `mob-review/scripts/lane_stats.spec.py` |
| C2 | A | a `skipped (...)` status is not a run. A `ran (returned inScope false)` status is a run with no findings | decision table | Unit | `lane_stats.spec.py` |
| C3 | A | a persona with zero findings shows `—` as its kept rate, not an error | BVA | Unit | `lane_stats.spec.py` |
| C4 | F, G | `guard-files` match: an include glob matches, a `!` glob excludes a test file, and no match gives `skip <lane> no file matches` | EP | Unit | `mob-review/scripts/panel.spec.py` |
| C5 | F, G | `judge-hunks` matches an added or removed line, and ignores the same text on a context line | EP | Unit | `panel.spec.py` |
| C6 | F, G | `panel-model` prints its role. A lane without the key prints `mechanical reviewer` | EP | Unit | `panel.spec.py` |
| C7 | F | a lane with no `guard-files` is a judge lane on any diff | decision table | Unit | `panel.spec.py` |
| C8 | L | the size line counts added and removed lines, leaves out lockfiles, generated files, and snapshots, and says `over limit` at 401 lines and not at 400 | BVA | Unit | `panel.spec.py` |
| C9 | I | an addendum with `extends: <lane>` joins that lane's line. An addendum for a skipped lane adds no line. An addendum for an unknown lane gives a warning line and no launch | decision table | Unit | `panel.spec.py` |
| C10 | C, D, E, N | over the real repo: every `persona-*` frontmatter parses, every `SKILL.md` is at or under 10 KB, `PANEL.md` has no Guard column, and every `persona-*` path that a skill in `skills/` names resolves to a folder or file | EP | Integration | `panel.spec.py`, class `RealRepo` |
| C11 | C | each of the 25 old lane names appears as a section heading or a reference file of its new lane | EP | Integration | `panel.spec.py`, class `RealRepo` |
| C12 | H | a replay of the old diffs finds each old CR finding, or the plan records it as a known loss | heuristics | Manual | agent run, step 5.1 |
| C13 | J, K | a minor performance finding is dropped, and a CR finding with no production failure shows as a nit | decision table | Manual | agent run on a throwaway branch, step 4.2 |
| C14 | M | `persona-ui` raises a finding on a new error message with no recovery step | EP | Manual | agent run on a throwaway branch, step 3.5 |
| C15 | O | the pre-commit hook passes on the branch, and its scrub test passes | EP | Integration | `.githooks/pre-commit`, `sh .githooks/pre-commit_test.sh` |

### Not testing

- B: the veto is a judgement that the agent records in this plan. The step's done line is the check.
- The overbridge workspace features: out of scope in the spec.

## Steps

### Phase 1: Lane stats decide the merge

- [x] **1.1. Print lane stats from the review reports.** Seam: `lane_stats.py <report paths>`. Conditions: C1, C2, C3.
  - Write `skills/engineering/skills/mob-review/scripts/lane_stats.py` test-first. It reads the `<script id="runs">` JSON of each report, and prints one markdown row per persona: runs, findings, kept findings, kept rate.
  - Run it on the 15 reports on this machine. Put the table in Progress. The table holds only persona names and counts, so it names no employer code.
  - Done: `lane_stats.spec.py` passes, and the table is in Progress. Proves A.
- [x] **1.2. Check the merge map against the stats.** Kind: docs.
  - For each lane in a merge group, and for `persona-pr-size`, read its runs and kept rate. A lane with few runs and a high kept rate stays apart. Drop that lane from its group in this plan, and write the reason in Context.
  - Done: Context lists each merge that the stats cancel, with its reason, or says that the stats cancel none. Proves B.

### Phase 2: The script picks the panel

- [x] **2.1. Compute the PR size in Step 1, and delete the pr-size lane.** Seam: `panel.py` size line. Conditions: C8.
  - Write the size part of `skills/engineering/skills/mob-review/scripts/panel.py` test-first. `mob-review` Step 1 runs it and puts the line count in the report. Over the limit, the report gets one split proposal line and one "unrelated concerns" line.
  - Delete `persona-pr-size`. Change each `→ persona-pr-size` line in other personas to point at the Step 1 size line.
  - Done: the C8 tests pass. A run on a diff over 400 lines prints `over limit`, and `mob-review` has no pr-size lane. Proves L.
- [x] **2.2. Move every guard and model to persona frontmatter, and launch from the script.** Seam: `panel.py` lane lines. Conditions: C4, C5, C6, C7, C10.
  - Add the lane part of `panel.py` test-first. Then give each current persona `guard-files`, `judge-hunks`, and `panel-model` from its `PANEL.md` row and the Model section.
  - Delete the Guard column and the Model list from `PANEL.md`. Keep the Reviews column and Known overlaps. `mob-review` Step 2 runs the script, launches each `launch` lane, greps each `judge` lane, and launches it when in doubt. Change the rule in `skills/engineering/CLAUDE.md` that says a guard change needs a `PANEL.md` change.
  - Done: the C4 to C7 tests and the C10 checks for E pass. `panel.py` on this branch's own diff prints a launch, judge, or skip line for each lane. Proves E, F, G.

### Phase 3: Merge the lanes

Each merge step makes `persona-<new>` with the six sections in order. Each old lane becomes a section under What you review, with its rule numbers kept behind its old lane name. A section that only some diffs need moves to `references/<old lane>.md`, with one line that says which hunks load it. The new frontmatter is the union of the old guards. The step deletes the old folders, and changes every reference to them in `skills/`, `docs/`, `README.md`, and `CLAUDE.md` files, `PANEL.md` Known overlaps, `BRIEF-EXTRAS.md`, and the calibration backlog format. Each step runs the C10 and C11 checks for its lanes.

- [x] **3.1. Merge comments, naming, and typing into persona-readability.** Seam: `persona-readability/SKILL.md`. Conditions: C10, C11.
  - Done: `persona-readability` exists, the three old folders are gone, and C10 and C11 pass for them.
- [x] **3.2. Merge code-quality, architecture, and best-practice into persona-structure.** Seam: `persona-structure/SKILL.md`. Conditions: C10, C11.
  - `/update-personas` names `persona-best-practice` for its version check. Point it at the new reference file.
  - Done: `persona-structure` exists, `/update-personas` names the new path, and C10 and C11 pass.
- [x] **3.3. Merge error-handling, async-state, and resilience into persona-failure-paths.** Seam: `persona-failure-paths/SKILL.md`. Conditions: C10, C11.
  - Done: `persona-failure-paths` exists, and C10 and C11 pass for its lanes.
- [x] **3.4. Merge test-design, test-quality, and vitest into persona-tests.** Seam: `persona-tests/SKILL.md`. Conditions: C10, C11.
  - `/self-improve` writes the hotspots that `persona-test-design` reads, and names it in two files. Point both at `persona-tests`. Keep the test-design cap of five findings for its section.
  - Done: `persona-tests` exists, `/self-improve` names it, and C10 and C11 pass.
- [x] **3.5. Merge a11y, design-system, and i18n into persona-ui, with the copy rules.** Seam: `persona-ui/SKILL.md`. Conditions: C10, C11, C14.
  - Add a generic UI copy section: heading and button case follows the repo's sibling strings, and an error message says how to recover. A repo's house style goes in an addendum.
  - Done: `persona-ui` exists, C10 and C11 pass, and a run on a throwaway diff that adds an error message with no recovery step returns a finding. Proves M.
- [x] **3.6. Merge form-behaviour, text-input, value-display, url-state, and file-upload into persona-ui-input.** Seam: `persona-ui-input/SKILL.md`. Conditions: C10, C11.
  - Move each lane's `fixtures.md` and `catalogue.md` to `persona-ui-input/references/<old lane>/`. Change the `/sad-path` lane table to the new paths.
  - Done: `persona-ui-input` exists, `/sad-path` links resolve, and C10 and C11 pass.
- [x] **3.7. Merge vue-reactivity, tanstack, and bundle-size into persona-performance.** Seam: `persona-performance/SKILL.md`. Conditions: C10, C11.
  - Done: `persona-performance` exists, and C10 and C11 pass for its lanes.
- [x] **3.8. Merge integration-test and browser-e2e into one persona-integration-test.** Seam: `persona-integration-test/SKILL.md`. Conditions: C10, C11.
  - Done: one `persona-integration-test` covers both suites, `persona-browser-e2e` is gone, and C10 and C11 pass.
- [x] **3.9. Prove the merged panel.** Seam: `panel.spec.py` class `RealRepo`. Conditions: C10, C11.
  - Run the full `RealRepo` class. Count the lanes. Check each `persona-*` path that `/sad-path`, `/self-improve`, `/update-personas`, and `/visualise-pr` read. Change the README skill table, the engineering `CLAUDE.md` Personas section, and the plugin version to match.
  - Done: `RealRepo` passes, the lane count is in this line, and each of the four callers resolves its paths. Proves C, D, N. Result: 20 lanes.

### Phase 4: Addenda and merge triage

- [x] **4.1. Join a repo's addendum to its lane brief.** Seam: `panel.py` addendum part. Conditions: C9.
  - Add the addendum part of `panel.py` test-first, with `--repo`. `mob-review` Step 3 adds one line to the lane brief: read the addendum after the persona, and its rules win on a conflict. Document the file in `docs/agents/` setup text of `set-up-dev-workflow-skills`.
  - Done: the C9 tests pass, and a run with a throwaway `docs/agents/personas/ui.md` names it in the `persona-ui` brief and launches no extra subagent. Proves I.
- [x] **4.2. Triage findings at the merge.** Seam: `mob-review` Step 4. Conditions: C13.
  - Add two rules to Step 4: drop a performance finding with a minor cost, and show a change-requested finding as a nit when it names no production failure.
  - Done: on a throwaway branch, the report drops the minor performance finding and shows the second finding as a nit. Proves J, K.

### Phase 5: Replay and scrub

- [x] **5.1. Replay past review diffs through the new panel.** Seam: `/mob-review`, end to end. Conditions: C12.
  - Pick up to five reports with change-requested findings. Rebuild each diff from the `Base`, head, and `Folder` meta. Run the new panel on it. Compare the subagent count and the CR findings with the old run.
  - Done: a table in Progress gives old and new subagent counts for each replay, and each old CR finding is found again or is listed under Follow-ups as a known loss. Proves H.
- [x] **5.2. Run the scrub over the branch.** Seam: `.githooks/pre-commit`. Conditions: C15.
  - Run `.githooks/pre-commit` from the repo root, and `sh .githooks/pre-commit_test.sh`.
  - Done: both pass on the branch head. Proves O.
- [x] **5.3. Test.** Run the gates from Context: `python3 panel.spec.py`, `python3 skills/engineering/skills/work-on/scripts/check_principles.py .`, and both hook tests. This step changes no behaviour.
  - Done: the gates are green.
- [x] **5.4. Review.** Depends on every earlier step. Review the branch with this plan: `/Users/danielkeefer/studio/code/xxkeefer-skills.feat-mob-review-lane-merge/.ai/plan_mob-review-lane-merge.md`. This step changes no code.
  - Done: the report path and the reviewed base and head SHAs are in this line. Report: `.ai/review_feat-mob-review-lane-merge.html`, run 1. Base 26b7bc3, reviewed head 87bf465 (panel read 8d71c00).
- [x] **5.5. Test.** Run the project's test suite, and add a test for each changed behaviour that no test covers. This step changes no behaviour. Gates: `python3 skills/engineering/skills/mob-review/scripts/panel.spec.py`, `python3 skills/engineering/skills/work-on/scripts/check_principles.py .`, and both hook tests.
  - Done: the suite passes, and each behaviour that the branch changes has a test.
- [x] **5.6. Review.** Review the branch with this plan: `/Users/danielkeefer/studio/code/xxkeefer-skills.feat-mob-review-lane-merge/.ai/plan_mob-review-lane-merge.md`. This step changes no code. Run 1 of the report leaves row r1.1 open (Future: a shared glob module): do not raise it again, and do not raise a row that only repeats it. Run these lanes: correctness, readability, skills, structure, and tests, which raised findings in run 1, and each lane that `panel.py` launches or judges for the diff from 8d71c00 to the new head.
  - Done: the report path and the reviewed base and head SHAs are in this line. Report: `.ai/review_feat-mob-review-lane-merge.html`, run 2. Base 26b7bc3, reviewed head 5f90faf (panel read 39e8967).
- [x] **5.7. Test.** Run the project's test suite, and add a test for each changed behaviour that no test covers. This step changes no behaviour. Gates: `python3 skills/engineering/skills/mob-review/scripts/panel.spec.py`, `python3 skills/engineering/skills/work-on/scripts/check_principles.py .`, and both hook tests.
  - Done: the suite passes, and each behaviour that the branch changes has a test.
- [x] **5.8. Review.** Review the branch with this plan: `/Users/danielkeefer/studio/code/xxkeefer-skills.feat-mob-review-lane-merge/.ai/plan_mob-review-lane-merge.md`. This step changes no code. Row r1.1 stays open (Future: a shared glob module): do not raise it again, and do not raise a row that only repeats it. Run these lanes: skills and ac-check, which raised findings in run 2, and each lane that `panel.py` launches or judges for the diff from 39e8967 to the new head.
  - Done: the report path and the reviewed base and head SHAs are in this line. Report: `.ai/review_feat-mob-review-lane-merge.html`, run 3. Base 26b7bc3, reviewed head 60fa2e3.
- [x] **5.9. Blast-radius fix: point the calibration backlog at the merged lanes.** Kind: docs. The backlog is `${XDG_STATE_HOME:-$HOME/.local/state}/self-improve/improve-personas.md`, outside the repo, so this step makes no commit.
  - In each `open` entry whose heading names a deleted lane, change the heading to the new lane with the old lane in brackets, such as `## persona-structure (code-quality): ...`. The merge map in Context gives the new lane. Keep each Evidence line as it is.
  - Set the `persona-pr-size` entry to `Status: rejected`, with one line that says the lane is deleted and the Step 1 `size:` line replaces it.
  - Done: the blast-radius proof script in Progress exits 0.
- [ ] **5.10. Push.** Push the branch and open a draft PR with `/create-pr @/Users/danielkeefer/studio/code/xxkeefer-skills.feat-mob-review-lane-merge/.ai/plan_mob-review-lane-merge.md`.
  - Done: the draft PR URL is in this line.

## Suggested skills

- `/build @/Users/danielkeefer/studio/code/xxkeefer-skills.feat-mob-review-lane-merge/.ai/plan_mob-review-lane-merge.md`: every step, then the test and review loop, from the worktree.
- `/implement @/Users/danielkeefer/studio/code/xxkeefer-skills.feat-mob-review-lane-merge/.ai/plan_mob-review-lane-merge.md`: one step per session, from the worktree.
- `/tdd`: each step that changes behaviour.
- `/engineering:mob-review`: the review step.
- `/create-pr`: the push step.

## Follow-ups

Known losses from the step 5.1 replay. Each one is an old change-requested finding that the new lane did not raise on one run. A control run of the old persona, or the fact that the merge did not change the lane, shows the cause.

- Replay 1, correctness: a compass window one day too long, and a month step that does not divide 12. The merge did not change this lane, so the cause is run variance.
- Replay 1, skills: two skills use different old-layout tests. The merge did not change this lane, so the cause is run variance.
- Replay 3, architecture section of `persona-structure`: a legacy module owns new policy and state. The old `persona-architecture` also missed it on a control run. The old CR was a nit that the plan raised to CR.
- Replay 4, correctness: a round trip that never closes. The merge did not change this lane, so the cause is run variance.
- Replay 5, production-protector: settings pages read a cache that can be 4 hours old. The merge did not change this lane, so the cause is run variance.
- Replay 5, vue-reactivity section of `persona-performance`: a non-reactive cache read inside a computed. The old `persona-vue-reactivity` also missed it on a control run. `persona-correctness` raised a CR at the same line, for the same wrong icon, with another cause.
- Replay 5, comments section of `persona-readability`: a hack comment over a test-only branch. The lane reports the comment as a moved-comment nit. The old `persona-comments` gave the same nit on a control run.
- Guard gaps that the frontmatter cannot express (Progress, guard audit): spec files of a standalone E2E suite for architecture, privileged test accounts for production-protector, a `.vue` change with no reactivity line, an integration-suite config change with no Playwright or MSW line, and an extensionless shell script outside `bin/` and `.githooks/`. Each needs a `panel.py` change.

## Progress

- 2026-12-02: plan written on `feat/mob-review-lane-merge`.
- 2026-12-02: step 1.1 done. `lane_stats.py` reads 15 reports and finds 39 coverage tables (panel runs and light runs), not 21. A kept finding is a CR, or a Nit or Future row whose result starts with `fixed`, `applied`, or `posted`. A status such as `ran, fixed` gives no count, so the table does not count it. Read a low kept rate with this limit. The table:

| Persona | Runs | Findings | Kept | Kept rate |
| --- | --- | --- | --- | --- |
| correctness | 38 | 22 | 18 | 82% |
| test-design | 38 | 46 | 9 | 20% |
| test-quality | 37 | 14 | 7 | 50% |
| code-quality | 36 | 42 | 5 | 12% |
| comments | 35 | 18 | 14 | 78% |
| vitest | 28 | 16 | 0 | 0% |
| architecture | 27 | 16 | 2 | 12% |
| typing | 27 | 19 | 1 | 5% |
| vue-reactivity | 27 | 3 | 2 | 67% |
| naming | 26 | 12 | 0 | 0% |
| security | 23 | 0 | 0 | — |
| ac-check | 22 | 3 | 0 | 0% |
| production-protector | 22 | 4 | 1 | 25% |
| best-practice | 21 | 1 | 0 | 0% |
| async-state | 20 | 11 | 11 | 100% |
| a11y | 19 | 8 | 0 | 0% |
| bundle-size | 16 | 0 | 0 | — |
| tanstack | 16 | 2 | 0 | 0% |
| design-system | 15 | 2 | 0 | 0% |
| error-handling | 15 | 5 | 1 | 20% |
| i18n | 12 | 3 | 0 | 0% |
| pr-size | 11 | 2 | 0 | 0% |
| url-state | 11 | 3 | 1 | 33% |
| analytics | 10 | 5 | 1 | 20% |
| form-behaviour | 9 | 1 | 1 | 100% |
| resilience | 9 | 4 | 2 | 50% |
| value-display | 9 | 3 | 0 | 0% |
| api-integrity | 8 | 2 | 1 | 50% |
| skills | 6 | 15 | 10 | 67% |
| text-input | 6 | 2 | 0 | 0% |
| decisions-log | 2 | 0 | 0 | — |
| charts | 1 | 0 | 0 | — |
| scrub (orchestrator) | 1 | 2 | 2 | 100% |

- 2026-12-02: step 1.2 done. The stats cancel no merge and no deletion. Context lists the test and the result for each merge group. Async-state is the nearest case, so step 3.3 keeps its rules in the `SKILL.md` body.
- 2026-12-02: step 2.1 done. `panel.py` prints the size line, and its 9 C8 tests pass. On the branch diff vs `main` before this step, it prints `size: 505 changed lines, over limit`. `mob-review` Step 1 runs it, and writes a Split line and a Concerns line when the size is over the limit. `REPORT.md` puts them in the run `meta`. `persona-pr-size` is gone, and each pointer to it names the Step 1 `size:` line. Its Test weight rule moved to `persona-test-quality` as rule 7.
- 2026-12-02: step 2.2 done. Each of the 37 personas has `guard-files`, `judge-hunks`, and `panel-model` in its frontmatter. `panel.py` prints a launch, judge, or skip line for each lane, then the size line. Its 29 tests pass, with the C4 to C7 and C10 checks. `PANEL.md` has no Guard column and no Model list. On this branch's diff vs `main`, it launches 6 lanes, judges 3 (ac-check, api-spec, decisions-log), and skips 28. `mob-review` Steps 1 to 3, `BRIEF-EXTRAS.md`, `CALIBRATION.md`, `update-personas`, the engineering `CLAUDE.md`, and the utility `models.md` section now name the frontmatter.

- 2026-12-02: step 3.1 done. `persona-readability` holds comments as a section in `SKILL.md` (6.8 KB), and naming and typing in `references/naming.md` and `references/typing.md`, with each rule number kept. The old three folders are gone, and each pointer to them names `persona-readability`. `RealRepo` has a `MERGED` map: each later merge step adds one line, and gets the C11 check and the 10 KB check for its lane. A new C10 test checks that each `persona-<name>` in a markdown file names a folder. `panel.spec.py` passes 31 tests.

- 2026-12-02: step 3.2 done. `persona-structure` holds a 5.1 KB `SKILL.md` with a Guard line for each section, and code-quality, architecture, and best-practice in `references/<old lane>.md`, with each rule number kept. The 16 old reference files moved beside them. The lane has the `reviewer` role, because architecture had it. `/update-personas` Part A names `persona-structure/references/`. Each pointer to the old lanes names `persona-structure`, with a rule cited as `(code-quality 10)` or `(architecture 4)`. `panel.spec.py` passes 31 tests.

- 2026-12-02: step 3.3 done. `persona-failure-paths` holds async-state as a section in `SKILL.md` (10,176 bytes), as step 1.2 recorded, and error-handling and resilience in `references/error-handling.md` and `references/resilience.md`, with each rule number kept. The three `diff-signals.md` files are now `<lane>-diff-signals.md`. The resilience catalogue and fixtures keep their names. The old three folders are gone, and each pointer to them names `persona-failure-paths`. `panel.spec.py` passes 31 tests.

- 2026-12-02: step 3.4 done. `persona-tests` holds a 5.6 KB `SKILL.md` with a Guard line for each section, and test-design, test-quality, and vitest in `references/<old lane>.md`, with each rule number kept. The 10 old reference files moved beside them. The lane has the `reviewer` role, because test-design had it, and its `guard-files` are the union of the three old lists. The SKILL.md keeps the test-design cap of five findings. `/self-improve` and its `defect-mining.md` name `persona-tests`. ADR 0012 names the old lane as a section of `persona-tests`, because the C10 check reads every markdown file. `panel.spec.py` passes 31 tests.

- 2026-12-02: step 3.5 merge done, C14 live check pending. `persona-ui` holds a 7.4 KB `SKILL.md` with a Guard line for each section, and a11y, design-system, and i18n in `references/<old lane>.md`, with each rule number kept. The three `diff-signals.md` files are now `<lane>-diff-signals.md`. The new copy section holds `copy 1` (heading and button case follows sibling strings) and `copy 2` (an error message says how to recover), and names the `docs/agents/personas/ui.md` addendum for house style. Each pointer to the old lanes names `persona-ui`. `panel.spec.py` passes 31 tests. The step stays open until a `persona-ui` run on a throwaway diff with an error message that has no recovery step returns a `copy 2` finding.
- 2026-12-02: step 3.5 done. C14 passed: `panel.py` made `ui` a judge lane on a throwaway `.vue` diff that adds the error "Something went wrong." with no Retry control, and a `persona-ui` run at the mechanical reviewer role returned one `copy` Nit on that line, with a recovery step as its suggestion. Proves M.

- 2026-12-02: step 3.6 done. `persona-ui-input` holds a 9.7 KB `SKILL.md` with a Guard line for each of its five sections, and each old lane body in `references/<old lane>.md`, with each rule number kept. Each old lane's other files, with its `fixtures.md` and `catalogue.md`, are in `references/<old lane>/`. The `/sad-path` lane table links `persona-ui-input/SKILL.md` and the new fixture and catalogue paths, and each of its links resolves. Each pointer to the old lanes names `persona-ui-input`, with a rule cited as `(value-display 2)`. `panel.py` now sorts lanes by folder name, because `persona-ui-input` sorted before `persona-ui`. `panel.spec.py` passes 31 tests.

- 2026-12-02: step 3.7 done. `persona-performance` holds a 6.7 KB `SKILL.md` with a Guard line for each section, and vue-reactivity, tanstack, and bundle-size in `references/<old lane>.md`, with each rule number kept. The two `diff-signals.md` files are now `<lane>-diff-signals.md`, and the other reference files moved beside them. The bundle-size Out of section list keeps its pointer to the Step 1 `size:` line. The vue-reactivity category is now `vue-reactivity`, not `reactivity`. Each pointer to the old lanes names `persona-performance`, with the section in brackets, and `README.md` and `PANEL.md` have one row for the lane. `panel.spec.py` passes 31 tests.
- 2026-12-02: step 3.8 done. `persona-integration-test` holds a 4.0 KB `SKILL.md` with a Guard line for each section, and integration-test and browser-e2e in `references/<old lane>.md`, with each rule number kept. `persona-browser-e2e` is gone, and each pointer to it names `persona-integration-test`. The C11 test skips the folder check for the old lane that keeps the new lane's name. A mutation check proved that C11 still goes red for browser-e2e. `panel.spec.py` passes 31 tests.
- 2026-12-02: step 3.9 done. The panel has 20 lanes. `RealRepo` checks every persona `SKILL.md` for the 10 KB limit, and checks the lane count. `persona-charts` rules 7 and 8 moved to `references/axes-and-tooltips.md`, and `persona-production-protector` rule 5 moved to `references/flag-mechanics.md`, each with a load line and its rule number. The largest `SKILL.md` is now 10,234 bytes. Each `persona-*` path in `/sad-path`, `/self-improve`, `/update-personas`, and `/visualise-pr` resolves. The README table has 20 rows, the engineering `CLAUDE.md` Personas section names 20 broad lanes and `panel.py`, and the engineering plugin is 4.0.0. The marketplace registry holds no version. `panel.spec.py` passes 33 tests.
- 2026-12-02: step 4.1 done. `panel.py --repo <path>` reads `docs/agents/personas/*.md`, and adds `addendum <path>` to the launch or judge line of the lane that the `extends` key names. An addendum for a skipped lane adds nothing. An addendum for an unknown lane, or with no `extends` key, prints a `warn addendum` line and launches nothing. The 7 C9 tests pass, and a mutation check of the skip rule and of the warn line turned each test red. `mob-review` Step 1 passes `--repo`, Step 2 reads the `warn` line, Step 3 adds the addendum line to the lane brief, and `REPORT.md` puts `Addenda` in the run `meta`. `set-up-dev-workflow-skills` documents the file, and the utility plugin is 1.36.0. A throwaway repo in `/tmp` with `docs/agents/personas/ui.md` (`extends: ui`) and a `.vue` diff printed `judge ui mechanical reviewer <[A-Za-z/] addendum <path>/ui.md`, and 21 lines with and without `--repo`. Proves I. `panel.spec.py` passes 40 tests.

- 2026-12-02: step 4.2 rules in, C13 live check pending. `mob-review` Step 4 now triages each finding from its JSON alone (`severity`, `category`, `summary`, `detail`), before the nit drop on someone else's code. It drops a `persona-performance` finding unless `summary` or `detail` names work that grows with the input, work on each render, keystroke, scroll, or request, or a measured number. It shows a `change-requested` finding as a `nit` unless it names a production failure: wrong output, lost or bad data, a crash or an unhandled error, a security hole, or a page or flow that does not work. `persona-ac-check` findings are exempt. The step stays open until a panel run on a throwaway branch drops a minor performance finding and shows a CR with no production failure as a nit. `panel.spec.py` passes 40 tests.
- 2026-12-02: step 4.2 done. C13 ran twice with a fresh orchestrator agent on six lane findings. Run 1 dropped the minor performance finding and showed the missing-test CR as a nit, but it also cut a 200-request fan-out CR to a nit. Commit f76082c counts a performance cost that the minor-cost rule keeps as a production failure. Run 2 dropped P1, kept P2 and the bad-data CR at change-requested, showed the missing-test and duplicate-helper CRs as nits, and held the ac-check CR apart. Proves J and K.

- 2026-12-02: guard coverage audit done (commit d4dfc9a). Each old guard at b285121 was compared with the frontmatter of its new lane. Eight losses are fixed in the frontmatter, each with a RealRepo test that failed first: failure-paths takes JS files and company or account switch lines, structure, tests, and correctness take more languages and bin and githook scripts, tests takes `*Tests.*`, ui takes JS, JSX, Less, and Sass, ui-input takes nested field reads, and performance and analytics take JS outside apps and libs. Four losses need a `panel.py` change, because a glob cannot include a file that a `!` glob excludes, and a judge-hunk cannot apply to one path only: architecture on spec files of a standalone E2E suite, production-protector on a test diff that provisions privileged accounts, vue-reactivity on a `.vue` change with no matching line, and integration-test on an `apps/*/tests/integration` change with no matching line. Shell scripts with no extension outside `bin/` and `.githooks/` stay a loss, because a glob cannot read a shebang. `panel.spec.py` passes 48 tests.

- Decision log: decisions_mob-review-lane-merge.tsv
- 2026-12-02: step 5.1 done. Five replays: three old light runs and two old full panels, from three repos. The run ran only the 12 lanes that own an old change-requested finding, each blind on the full diff. `panel.py` gives the lane counts. The decision log records this choice.

| Replay | Old run | Old subagents | New lanes | Old CRs | Found | Partial | Missed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | light | 6 | 8 | 3 (and 2 from the orchestrator scrub, not a lane) | 0 | 0 | 3 |
| 2 | light | 6 | 9 | 4 | 4 | 0 | 0 |
| 3 | light | 9 | 9 | 2 | 1 | 0 | 1 |
| 4 | full | 21 | 11 | 1 | 0 | 0 | 1 |
| 5 | full | 23 | 12 | 7 | 4 | 2 | 1 |

  - Subagents: the two full-panel replays drop from 21 to 11 and from 23 to 12. The three light runs ran only the essential lanes, so the new full panel launches the same number or more there.
  - Before the run, the prep found that `persona-failure-paths` skipped a `.js` file with an empty catch. A guard audit restored 8 coverage losses from the merge (d4dfc9a, 886d6b0).
  - Controls: the old architecture, vue-reactivity, comments, and typing personas from b285121 ran on the same diffs. The first three gave the same result as the new lane. The old typing persona raised a CR (a double cast in a spec fixture) that the new readability lane missed on two runs, because the lane did not read `references/typing.md`. Commit be0b488 adds a Sections rule to `PERSONA-CONTRACT.md`: a lane reads the file of each section whose guard holds. A third run then raised the typing CR.
  - Each miss is under Follow-ups. Five are in lanes that the merge did not change. Proves H.

- 2026-12-02: step 5.2 done. `.githooks/pre-commit HEAD` passes over the full tree at the branch head, and `core.hooksPath` is `.githooks`, so the hook also ran on each of the 37 commits. `pre-commit_test.sh` passes. Proves O.
- 2026-12-02: step 5.3 done. `lane_stats.spec.py` (8 tests) and `panel.spec.py` (48 tests) pass, `check_principles.py` exits 0, and both hook tests pass.
- 2026-12-02: step 5.4 done. The panel ran 7 lanes on base 26b7bc3 and head 8d71c00, and raised 13 findings. Fix commit 87bf465 settles 12: non-ASCII paths now reach `panel.py` unquoted, the minor-cost drop applies only to `bundle-size`, the guard-change command path is right, a quoted guard item fails the spec, `panel.py` uses argparse, the Split and Concerns block moved to `OVER-LIMIT.md`, and `lane_stats.py` with its spec is deleted. Row r1.1 (Future) stays open. The fix changes runtime behaviour, so `/build` added steps 5.5 and 5.6 as a new round. Two calibration entries went to the backlog.
- 2026-12-02: step 5.5 done. `panel.spec.py` passes 51 tests, `check_principles.py` exits 0, both hook tests pass, and the scrub passes at the head. The bundle-size triage rule is prose with no script, so no unit test covers it. The C13 check in step 4.2 is its closest real check.
- 2026-12-02: step 5.6 done. The fix round ran 6 lanes and raised 2 findings, and fix commit 5f90faf settles both. The production-failure exception covered only `bundle-size`, so a kept tanstack cost CR became a nit again. It now covers each `persona-performance` cost that names a cost signal, and a C13 rerun with seven findings keeps the fan-out CR, drops the minor bundle-size finding, and keeps the reactivity nit. The decision log records the deletion of `lane_stats.py`. The fix changes the triage rule, so `/build` added steps 5.7 and 5.8. Step 5.8 is the third review since approval, so the loop stops after it.
- 2026-12-02: step 5.7 done. `panel.spec.py` passes 51 tests, `check_principles.py` exits 0, and both hook tests pass. The C13 rerun is the closest real check of the triage rule.
- 2026-12-02: step 5.8 done. The fix round ran ac-check, correctness, and skills on the 2-line change since 39e8967, and all three are clean. The loop stops by `/build` rule 7.3. Row r1.1 (Future: a shared glob and frontmatter module) stays open in the report.
- 2026-12-02: `/blast-radius` verdict: `risk`. Playbook: work-on `new-ticket.md`, step 4. Next: `/build` runs step 5.9, then `/ship` (step 5 of the playbook) runs step 5.10.
  - What it does outside the diff: 25 `persona-*` skills are gone, so each reader that names a lane by its old name now names no folder. The repo readers are clean, because the `RealRepo` C10 check covers each markdown file in the repo.
  - Safety fact: each reader of a lane name, in the repo and in the machine state that the skills read, names one of the 20 lanes. Rung 4. The repo half passes, and the backlog half fails, so the fact is false today.
  - Proof command, from the worktree root. It exits 1 today and must exit 0 after step 5.9:

    ```sh
    python3 skills/engineering/skills/mob-review/scripts/panel.spec.py
    python3 - <<'PY'
    import os, re, sys
    lanes = {d for d in os.listdir("skills/engineering/skills") if d.startswith("persona-")}
    b = os.path.expanduser(os.environ.get("XDG_STATE_HOME", "~/.local/state") + "/self-improve/improve-personas.md")
    bad = []
    for block in re.split(r"(?m)^## ", open(b).read())[1:]:
        m = re.match(r"(persona-[a-z0-9-]+)", block.splitlines()[0])
        if m and "Status: open" in block and m.group(1) not in lanes:
            bad.append(m.group(1))
    print(len(lanes), "lanes;", len(bad), "open backlog entries name a deleted lane:", sorted(set(bad)))
    sys.exit(1 if bad else 0)
    PY
    ```

    Output: `Ran 51 tests ... OK`, then `20 lanes; 14 open backlog entries name a deleted lane: [architecture, code-quality, comments, design-system, error-handling, i18n, pr-size, resilience, tanstack, test-quality, url-state]` (each with the `persona-` prefix), exit 1.
  - Confirmed risk: `/self-improve` lists each `open` backlog entry as a row, and `/update-personas backlog` (`update-personas/SKILL.md:89`) applies each approved entry to the persona that its heading names. 14 open entries name a deleted folder. Chance: high, at the next `/self-improve` run. Cost: medium. The edit has no target, and the agent must guess the section. The `persona-pr-size` entry has no target at all. `mob-review/CALIBRATION.md:22` also matches a new signal to an open entry by its target name, so a new `persona-structure` entry does not join an old `persona-code-quality` entry. Fix: step 5.9.
  - Cleared: no work repo has `docs/agents/personas/` or a file that names an old lane, so no addendum and no rubric breaks. `~/.claude/rules/`, `~/.claude/tools/`, and `~/.claude/settings.json` name no old lane. The installed `~/.claude/AGENTS.md` models table still says "a `PANEL.md` line names the mechanical reviewer", but its source (`install-agents-md/sections/models.md:12`) names `panel-model`, and `mob-review` Step 3 reads the role from `panel.txt`. Run `/install-agents-md` after the merge. The marketplace loads the main worktree, so the change goes live only after the merge to `main`. The lifecycle of ADR 0017 does not hold the deletion, because the user approved the deletion and the major bump in the plan.
- 2026-12-02: step 5.9 done, in the work-on thread with no step subagent, because the step edits one file outside the repo. 14 open backlog headings now name the merged lane with the old lane in brackets, such as `persona-structure (code-quality)`. The `persona-pr-size` entry is `rejected`, with its reason. A copy of the old file is `improve-personas.md.bak-20261202` beside it. The blast-radius proof script prints `20 lanes; 0 open backlog entries name a deleted lane` and exits 0, so the safety fact is at rung 4 and the verdict is now `clear`. Next: `/ship`, which runs step 5.10.
- 2026-12-02: `/ship` gave go: the plan steps are done, `panel.spec.py` passes 51 tests, the review patch-id at 60fa2e3 matches the head with `.ai/` left out, the branch is in no stack, the repo has no `CONSTRAINTS.md`, and the tree is clean. `/create-pr` pushed the branch to `origin/feat/mob-review-lane-merge`, but `gh pr create` failed with `GraphQL: must be a collaborator`. The active `gh` account is the work account, which has `READ` on `xxKeefer/skills`, and `gh` has no token for `xxKeefer`. No PR exists, so step 5.10 stays open.
  - Stop: H3, work-on playbook `new-ticket.md` step 5. Next: the user runs `gh auth login` for `xxKeefer` (or `gh auth switch`), then `/work-on` runs `/ship` again, which reruns step 5.10. The PR title is `feat(engineering): rebuild mob-review on 20 merged lanes with frontmatter guards`.
