---
doctype: spec
ticket: none
status: confirmed
goal: Rebuild the /mob-review panel on the overbridge design, with lane stats, merged lanes, frontmatter guards, addenda, merge triage, a computed PR size, and UI copy rules.
---

# Spec: mob-review panel rebuild on the overbridge design

## Intent

- Outcome: Rebuild `/mob-review` on the overbridge design: lane stats, about 20 merged lanes, frontmatter guards applied by a script, per-lane addenda, merge triage, PR size as a line count, and UI copy rules.
- User: The repo owner, on their own branches and on the work PRs they review.
- Why now: The upstream panel that this one copied cut its 39 narrow lanes to 16 broad lanes from its run counts. This panel still has the old 39-lane design.
- Success: Stats show runs and kept findings for each lane. On a replay of past review diffs, the merged panel spawns fewer subagents and keeps the same change-requested findings. `PANEL.md` holds no second copy of a guard.
- Constraint: The shipped personas name no employer code. Each merged persona `SKILL.md` stays under 10 KB, with the old lanes in reference files that load only when their hunks match. `/sad-path`, `/self-improve`, `/update-personas`, and `/visualise-pr` keep working.
- Out of scope: The overbridge workspace features (agent gate, hold mode), and calibration that edits personas by itself.

## Decisions

- Stats come first, from the JSON `runs` block of the existing `review_*.html` reports, with no new logging: the data already holds the persona of each finding and the skipped lanes.
- The stats can cancel a merge or a deletion: a lane with few runs and a high kept-finding rate stays.
- The merge follows the overbridge map: readability (comments, naming, typing), structure (code-quality, architecture, best-practice), failure-paths (error-handling, async-state, resilience), tests (test-design, test-quality, vitest), ui (a11y, design-system, i18n), ui-input (form-behaviour, text-input, value-display, url-state, file-upload), performance (vue-reactivity, tanstack, bundle-size), integration-test (integration-test, browser-e2e): it is proven upstream, and each old lane keeps its rules as a section or a reference file.
- The other lanes stay as they are (security, production-protector, ac-check, skills, shell, github-actions, api-spec, api-integrity, analytics, charts, decisions-log, correctness): no evidence yet says to merge them.
- Guards and models move to persona frontmatter (`guard-files`, `judge-hunks`, `panel-model`), and a Python script under `$SKILL_DIR`, written test-first, applies them: one source for each guard, and a repeatable panel choice.
- A judge lane, whose guard needs a reading of the hunks, gets a quick grep by the orchestrator, and launches when in doubt: the persona's own guard is the last check.
- A repo keeps its addenda in `docs/agents/personas/<lane>.md`, with `extends: <lane>` in the frontmatter: it sits beside the `docs/agents/` files that repos already have, and keeps house rules out of the shipped personas.
- An addendum never runs alone, and its rules win over the persona's on a conflict: same contract as upstream.
- PR size becomes a changed-line count in Step 1, and the "unrelated concerns" judgement becomes one line of the report: a number needs no subagent.
- The UI copy rules join `persona-ui` as a generic section: title case for headings and buttons follows the repo's siblings, and an error message says how to recover. House style goes in an addendum.

## Acceptance criteria

- [ ] **A.** Run the stats on the existing review reports → a table gives runs, findings, kept findings, and kept rate for each persona.
- [ ] **B.** Read the stats before the merge → each merge or deletion that the stats contradict is dropped or recorded with its reason in the plan.
- [ ] **C.** List the persona folders after the merge → the panel has about 20 lanes, and each old lane's rules exist as a section or a reference file of its new lane.
- [ ] **D.** Measure each persona `SKILL.md` → none is over 10 KB.
- [ ] **E.** Read `PANEL.md` → it holds no guard condition. Each guard lives only in its persona's frontmatter.
- [ ] **F.** Run the guard script on a changed-file list and a patch → it prints the lanes to launch with their models, the judge lanes, and each skipped lane with its reason.
- [ ] **G.** Run the guard script's tests → they pass, and each frontmatter key has a test.
- [ ] **H.** Replay the diffs of past review reports through the new panel → it spawns fewer subagents, and every change-requested finding of the old run is still found or is recorded as a known loss.
- [ ] **I.** Add `docs/agents/personas/<lane>.md` with `extends: <lane>` to a repo, and run the panel → the lane's brief names the addendum, and no subagent runs for the addendum alone.
- [ ] **J.** Run the panel on a diff with a minor performance cost → the report drops the finding.
- [ ] **K.** Run the panel on a change-requested finding with no production failure behind it → the report shows it as a nit.
- [ ] **L.** Run the panel on a diff over the size limit → Step 1 reports the line count and a split proposal, and no pr-size subagent runs.
- [ ] **M.** Run `persona-ui` on a diff that adds an error message with no recovery step → it raises a finding.
- [ ] **N.** Run `/sad-path`, `/self-improve`, `/update-personas`, and `/visualise-pr` after the merge → each one resolves every persona path that it reads.
- [ ] **O.** Commit the change → the pre-commit scrub passes, and no shipped persona names employer code.
