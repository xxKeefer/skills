---
doctype: plan
ticket: none
worktree: /Users/danielkeefer/studio/code/xxkeefer-skills.feat-no-gaps-feedback
branch: feat/no-gaps-feedback
status: approved
goal: A new /refine-stack that judges a whole stack's changeset in five dimensions, and builds and commits a refactor of each red dimension on the top branch, with no stop.
spec: .ai/spec_refine-stack.md
---

# Plan: /refine-stack

## Goal

Add `/refine-stack` to `engineering`, move the dimension yardstick into one shared `DIMENSIONS.md`, and run `/refine-stack` at the end of the `/work-on` map playbook.

- Scope: SCOPED. One new skill with a brief, one shared file, and one playbook row. The agent judged the scope inline, with no `/scope-ticket` run, because the spec has no tracker state.
- Estimate: 3 points.
- Precedent: `/visualise-pr` Step 3 sends one subagent for each theme with a brief, against the yardstick table. `/refine-stack` sends one subagent for each dimension against the same table. Step 1 moves the table into `DIMENSIONS.md`, and `/visualise-pr` reads it there with no change in behaviour. `/build` Step 1 item 1 is the precedent for steps added to a plan before its push step.
- Subtraction line: adds about 100 source lines (`refine-stack/SKILL.md`, `refine-stack/BRIEF.md`, `DIMENSIONS.md`) and no test lines. Deletes the yardstick table from `visualise-pr/SKILL.md` Step 3 and its placeholder in `visualise-pr/BRIEF.md`.

## Spec

`.ai/spec_refine-stack.md`. This plan builds all of it.

## Acceptance criteria

- [x] **A.** Run `/refine-stack` on the top branch of a stack of three PRs → the lanes judge the changeset from the base of the bottom PR to the top `HEAD`.
- [x] **B.** Run `/refine-stack` on a single PR → the lanes judge the PR's diff against its own base.
- [x] **C.** Run `/refine-stack` → it sends five lanes in one message, one for each dimension.
- [x] **D.** Read the brief of the Complexity lane → it holds the `/code-simplify` lens, the `DIMENSIONS.md` row for Complexity, the base, and the head.
- [x] **E.** Read the brief of a Module shape, Coupling, Pattern fit, or Testability lane → it holds the `/codebase-design` lens, the deletion test, and the `DIMENSIONS.md` row for that dimension.
- [x] **F.** A lane judges its dimension `better` or `no change` → it returns no steps.
- [x] **G.** A lane judges its dimension `worse` or `mixed` → it returns steps for its `worse` and `mixed` changes only, and each step names a whole-change problem against base, not a defect on one changed line.
- [x] **H.** A lane finds a problem in a file that the changeset does not touch, such as a duplicate → its step names that file.
- [x] **I.** Let `/refine-stack` finish with at least one red lane → the steps are in the top branch's plan, the plan passes `check_plan.py`, `/build` ran them with no stop, and each step is a commit on the top branch.
- [x] **J.** Let `/refine-stack` finish with five green lanes → it adds no step, runs no `/build`, and says all five dimensions are green.
- [x] **K.** Read `/visualise-pr` and `/refine-stack` → both read the yardstick from `DIMENSIONS.md`, and `/visualise-pr` holds no copy of the table.
- [x] **L.** Read the `/work-on` map playbook → `/refine-stack` runs once on the top branch when the map is done, before the `/retro` offer, with no stop. The new-ticket playbook does not name it.
- [x] **M.** Read the `/refine-stack` frontmatter → it has no `disable-model-invocation`.

## Context

From the spec, Intent:

- Outcome: a new `/refine-stack`: a build run with one focus. Five dimension lanes judge the whole changeset of a stack against its base. `/build` runs the steps of each red lane on the top branch, and commits each one.
- User: the user, at the end of a `/work-on` map run, or by hand on any branch or PR. A single PR is a stack of one.
- Why now: features are sliced into stacked PRs that first make it work. A refactor can only happen at the end, when the whole stack works. The eval found that the review panel never raised 71% of the changes that `/visualise-pr` judged worse, and 69% need a judgement of the whole change.
- Success: on a new `/visualise-pr` run of the stack after `/refine-stack`, fewer dimensions are `worse` or `mixed`.
- Constraint: ticket to PR with no breaks. No stop, no report, and the suite grows by one skill, one shared file, and one playbook row.
- Out of scope: the `/mob-review` triage and decisions-log fixes, a refinement step in `/work-on <ticket>`, and a loop to green.

From the spec, Decisions:

- The ideal is no refinement step. `/refine-stack` exists for the whole-stack view that a per-PR review cannot have.
- The changeset runs from the base of the bottom PR to the top `HEAD`. For a stack of one, it is the PR's own diff.
- Red means `worse` or `mixed`. Green means `better` or `no change`.
- A red lane plans steps only for its `worse` and `mixed` changes.
- Complexity uses the `/code-simplify` lens. The other four use the `/codebase-design` vocabulary, the deletion test, and their yardstick principles.
- The yardstick moves into one shared `DIMENSIONS.md`. This is the only edit to `/visualise-pr`.
- A lane can read any file at head. A defect on one changed line is out of lane.
- The steps go into the top branch's plan, and `/build` commits each one on the top branch.
- No stop and no HTML report.
- It is the last step of the map playbook, before the `/retro` offer. `/work-on <ticket>` does not change.
- It is model-invocable.

Planning decisions:

- Input: `@<plan path>` of the top branch. With no argument, the plan whose `branch` is the current branch, by the `/claim` search. With no plan, it writes `plan_refine-<branch>.md` with only the refactor steps, a `Test.` step, and a `Review.` step, and `status: approved`.
- Base: `gh stack view --json` gives the stack. The base is the base branch of the bottom layer. With no stack, or with no `gh` (push-only mode), the base is `git merge-base origin/<default branch> HEAD`. For a stack of one, both give the PR's base.
- The lanes run at the `reviewer` role. Each returns one JSON object: `dimension`, `verdict`, `reason`, and `steps`. A refactor keeps behaviour, so each step is `Kind: mechanical`, or names `Seam:` and the existing tests of the code that it moves as its conditions.
- The steps go before the push step under `### Refine stack`, one group for each red dimension in yardstick order, then one `Test.` step and one `Review.` step. When two lanes return steps on one file, both stay, in yardstick order.
- `/refine-stack` runs `/build @<plan path>` and ends. It pushes nothing. In the map playbook, the new step runs `/refine-stack`, then `/ship @<top plan path>`, which pushes the top branch and updates its draft PR with no stop.
- The map playbook runs it only when the map is done (step 1 gives no lines), not after each batch. A partial map is not a working stack.
- Version: the engineering plugin takes a minor bump, 4.1.0 to 4.2.0.
- Hotspot: `skills/engineering/README.md` has 11 fix commits. Its row rates one step higher.

Production gate: none. The marketplace loads this repo in place, so the skill is live at the next session start after the merge to `main`. From then, each finished map run refines its stack. This is safe because each step goes through `/build`, which runs the tests and the review loop, and a revert of the merge commit removes the playbook step.

Commit convention: `feat(engineering): <change>`, one commit per step. No Claude attribution line, because the commit-msg hook blocks it.

Branch: `/plan` claims the current branch, `feat/no-gaps-feedback`, which holds an earlier change.

Approval: the user approved the plan on 2026-12-03.

## Test approach

### Risks

| AC | Behaviour | Risk | Why |
| --- | --- | --- | --- |
| A | base of the bottom PR for a stack | H | a wrong base hides the lower PRs, which is the gap the skill exists for |
| B | own base for a stack of one | M | the fallback path |
| C | five lanes in one message | M | the fan-out that the later ACs rest on |
| D | Complexity brief holds its lens | L | brief text, checked by reading |
| E | other briefs hold their lens and yardstick | L | brief text, checked by reading |
| F | a green lane returns no steps | M | a wrong verdict starts refactors that nobody needs |
| G | red steps only, whole-change only | M | overlap with `/mob-review` is the main design risk |
| H | a step can name an untouched file | M | the eval's main gap |
| I | steps in the top plan, built and committed | H | edits a plan that `/build` reads. A bad edit blocks the end of every map run |
| J | five green lanes: no step, no build | M | a build with no steps still loops test and review |
| K | one copy of the yardstick | L | one grep |
| L | playbook position | M | every map run passes through it |
| M | no invocation flag | L | one grep |

### Conditions

| ID | AC | Condition | Technique | Level | Planned test |
| --- | --- | --- | --- | --- | --- |
| C1 | A | on a real gh stack of two or more layers, `gh stack view --json` gives the bottom base, and the lanes' base is that branch | EP | Manual | agent run, step 2, on a throwaway stack in this repo's remote, deleted after |
| C2 | B, C, D, E | a throwaway repo under `/tmp` with one branch: the base is the merge base, five lanes go out in one message, and each brief holds its lens, its row, base, and head | heuristics | Manual | agent run, step 2 |
| C3 | G, H, I | the branch copies a function from an untouched file and grows one function past its neighbours: a lane comes back red with a step that names the untouched file, the steps sit before the push step, `check_plan.py` exits 0, and `/build` makes one commit for each step | decision table | Manual | agent run, step 2 |
| C4 | F, J | a second branch with a small clean change: each lane is green, the plan does not change, and no `/build` runs | EP | Manual | agent run, step 2 |
| C5 | K | `grep -rn "Module shape" skills/engineering` prints only `DIMENSIONS.md` and the `refine-stack` brief | EP | Manual | step 1 and step 2 done lines |
| C6 | L, M | the map playbook row and its position, no row in the new-ticket playbook, and the frontmatter with no flag | EP | Manual | step 3 done line |

### Not testing

- Whether the refactors make a later `/visualise-pr` run better (the spec's Success line): it needs real stacks. The user sees it on the first map runs.
- No unit test: the change adds no script. Each behaviour is an agent rule in prose, so an agent run is the cheapest real check.

## Steps

- [x] **1. Move the yardstick into one shared file.** Kind: mechanical.
  - Move the yardstick table from `visualise-pr/SKILL.md` Step 3 into `skills/engineering/DIMENSIONS.md`, with one line on each dimension and the four verdict words. Point `visualise-pr/SKILL.md` Step 3 and `visualise-pr/BRIEF.md` at the file.
  - Done: `grep -rn "Module shape" skills/engineering` prints only `DIMENSIONS.md`, and `/visualise-pr` reads the same rows as before. Proves K for `/visualise-pr`.
- [x] **2. Refine a stack in one build run.** Seam: `refine-stack/SKILL.md`, with `@<plan path>` as the interface. Conditions: C1, C2, C3, C4, C5.
  - Write `refine-stack/SKILL.md`: find the plan and the base, send five lanes at the `reviewer` role in one message, add the red steps before the push step, check the plan, and run `/build`. Write `refine-stack/BRIEF.md`: the dimension, base and head, the `DIMENSIONS.md` row, the lens (the Step 3 list of `../code-simplify/SKILL.md` for Complexity, else `../codebase-design/SKILL.md` and the deletion test), the rules that a lane reads any file at head and that a line-level defect is out of lane, and the JSON return.
  - Run C2, C3, and C4 in a throwaway repo under `/tmp`. Run C1 on a throwaway two-layer stack, and delete its branches after. Delete each throwaway after its run.
  - Done: C1 to C5 hold, and the evidence is in this line. Proves A to J, M, and K for `/refine-stack`.
  - Decision (D1, 2026-12-04, user): option A. Before the plan edit, `/refine-stack` merges the steps that name one problem into one step that names each dimension that raised it. When two steps conflict, it keeps the step of the first dimension in yardstick order, and records the other as a decision. This replaces the planning decision "when two lanes return steps on one file, both stay".
  - Work so far: the skill is in commit `f88585b`. C1 holds: on a local two-layer `gh stack` under `/tmp`, the base from the top branch is the trunk merge base, the base of layer 1, and the changeset holds the files of both layers. C2 holds: five lanes went out in one message, each brief with its lens, its `DIMENSIONS.md` row, the base, and the head. C3 holds in part: all five lanes on the fixture branch came back `worse`, and each one named the untouched `util/text.py`. C4 holds: five lanes on the clean fixture branch came back `better` or `no change`, with no steps. C5 holds. After D1, commit `fd53c98` adds the merge rule. C3 holds: the merge rule turned the 11 lane steps into 2, one of them raised by all five lanes, and dropped 2 conflicting steps as decisions. The steps sat before the push step, `check_plan.py` exited 0, and the fixture build made one commit for each step (`f60cba9`, `af51b4f`) with no stop. The fixture suite passed 5 tests. The fixture Review step was skipped, because step 5 reviews the skill. All four throwaway repos under `/tmp` are deleted.
- [x] **3. Refine the stack at the end of each map run.** Kind: docs.
  - In `work-on/playbooks/map.md`, when step 1 gives no lines, run `/refine-stack @<top plan path>` on the top branch, then `/ship @<top plan path>`, before the `/retro` offer, with no stop. Check that `new-ticket.md` and `parallel.md` do not name it.
  - Add the `/refine-stack` row to `skills/engineering/README.md`. In `skills/engineering/CLAUDE.md`, add `DIMENSIONS.md` to the shared files table (read by `visualise-pr`, `refine-stack`), and `refine-stack` to the "Composed by other skills" table (called by the `work-on` map playbook, must keep model invocation and its `@<plan path>` argument). Bump `skills/engineering/.claude-plugin/plugin.json` to 4.2.0.
  - Done: C6 holds, the README and CLAUDE.md rows exist, and the version is 4.2.0. Proves L.
- [x] **4. Test.** Run `sh .githooks/pre-commit_test.sh`, `.githooks/pre-commit`, and `python3 skills/engineering/skills/work-on/scripts/check_principles.py .`. This step changes no behaviour.
  - Done: the gates are green. 2026-12-04: `pre-commit_test.sh`, `.githooks/pre-commit`, and `check_principles.py` all exit 0, run after step 3. Run them again after D1.
- [x] **5. Review.** Depends on every earlier step. Review the branch with this plan: `.ai/plan_refine-stack.md`. This step changes no code.
  - Done: the report path and the reviewed base and head SHAs are in this line. Report: `.ai/review_feat-no-gaps-feedback.html`. Base `d23917b`, reviewed head `501df6c` (panel read `4b42e25`). 6 findings fixed in `501df6c`, 1 Future open (r1.1).
  - Decision: the fix commit changes skill rules, so a new round of test and review follows (`/build` Step 2 item 7.2).
- [x] **6. Test.** Run `sh .githooks/pre-commit_test.sh`, `.githooks/pre-commit`, and `python3 skills/engineering/skills/work-on/scripts/check_principles.py .`. This step changes no behaviour.
  - Done: the gates are green. 2026-12-04: all three exit 0 at `29d8dd3`.
- [x] **7. Review.** Depends on every earlier step. Review the branch with this plan: `.ai/plan_refine-stack.md`. This step changes no code. Row r1.1 stays open: do not raise it again, or any row that only repeats it. Run the lanes that raised a finding in the last run (ac-check, correctness, decisions-log, skills), and each lane whose guard matches a file changed after `4b42e25`.
  - Done: the report path and the reviewed base and head SHAs are in this line. Report: `.ai/review_feat-no-gaps-feedback.html`, run 2. Base `d23917b`, reviewed head `d2afb37` (panel read `de5999f`). 3 findings fixed in `d2afb37`. Row r1.1 stays open.
  - Decision: the fix commit changes skill rules, so a third round of test and review follows. It is the last round (`/build` Step 2 item 7).
- [x] **8. Test.** Run `sh .githooks/pre-commit_test.sh`, `.githooks/pre-commit`, and `python3 skills/engineering/skills/work-on/scripts/check_principles.py .`. This step changes no behaviour.
  - Done: the gates are green. 2026-12-04: all three exit 0 at `f8276eb`.
- [x] **9. Review.** Depends on every earlier step. Review the branch with this plan: `.ai/plan_refine-stack.md`. This step changes no code. Row r1.1 stays open: do not raise it again, or any row that only repeats it. Run the lanes that raised a finding in the last run (correctness, skills), and each lane whose guard matches a file changed after `de5999f`.
  - Done: the report path and the reviewed base and head SHAs are in this line. Report: `.ai/review_feat-no-gaps-feedback.html`, run 3. Base `d23917b`, reviewed head `64415c2` (panel read `2fe60fd`). 1 finding fixed in `64415c2`.
  - Decision: this is the third review step, so the loop stops (`/build` Step 2 item 7). Row r1.1 stays open: it is Future tier, and a push-only map usually starts on the default branch, where the fallback base is correct. The user can tick it after QA.
- [ ] **10. Push.** Push the branch and open a draft PR with `/create-pr @.ai/plan_refine-stack.md`.
  - Done: the draft PR URL is in this line.

## Suggested skills

- `/build @.ai/plan_refine-stack.md`: every step, then the test and review loop, from the worktree.
- `/implement @.ai/plan_refine-stack.md`: one step per session, from the worktree.
- `/tdd`: step 2.
- `/engineering:mob-review`: the review step.
- `/create-pr`: the push step.

## Progress

- Decision log: decisions_refine-stack.tsv
- 2026-12-03: plan written on `feat/no-gaps-feedback`.
- 2026-12-03: step 1 done. `DIMENSIONS.md` holds the yardstick, and `/visualise-pr` reads it there. The grep for `Module shape` prints only `DIMENSIONS.md`.
- 2026-12-04: step 3 done. The map playbook runs `/refine-stack`, then `/ship`, on the top branch at new step 8, before the `/retro` offer (now step 9). Push-only mode pushes the top branch at step 8. `new-ticket.md` and `parallel.md` do not name it. The README and CLAUDE.md rows exist, and the version is 4.2.0.
- 2026-12-04: step 2 skill written, and C1, C2, C4, C5 checked. Step 4 gates green. D1 blocks the end of step 2 and step 5.
- 2026-12-04: step 2 done. D1 answered with option A. C1 to C5 hold.
- 2026-12-04: step 5 done. The panel fixed 6 findings in `501df6c`. One Future row stays open. A new test and review round follows.
- 2026-12-04: step 7 done. The fix round fixed 3 findings in `d2afb37`. A third and last round follows.
- 2026-12-04: step 9 done. The last round fixed 1 finding in `64415c2`. The loop stopped after the third review step. Row r1.1 stays open. Next: `/ship`.
