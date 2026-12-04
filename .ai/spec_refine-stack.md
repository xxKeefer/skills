---
doctype: spec
ticket: none
status: confirmed
goal: A new /refine-stack that judges a whole stack's changeset in five dimensions, and builds and commits a refactor of each red dimension on the top branch, with no stop.
---

# Spec: /refine-stack

## Intent

- Outcome: a new `/refine-stack`: a build run with one focus. Five dimension lanes judge the whole changeset of a stack against its base. `/build` runs the steps of each red lane on the top branch, and commits each one.
- User: the user, at the end of a `/work-on` map run, or by hand on any branch or PR. A single PR is a stack of one.
- Why now: features are sliced into stacked PRs that first make it work. A refactor can only happen at the end, when the whole stack works. An eval over seven PRs found that the review panel never raised 71% of the changes that `/visualise-pr` judged worse. 69% need a judgement of the whole change, and a per-PR review in a stack cannot see the PRs below it.
- Success: on a new `/visualise-pr` run of the stack after `/refine-stack`, fewer dimensions are `worse` or `mixed`.
- Constraint: ticket to PR with no breaks. `/refine-stack` adds no stop and no report, and the suite grows by one skill, one shared file, and one playbook row.
- Out of scope: the `/mob-review` fixes that the eval points at (the triage that turns architecture findings into nits, and the decisions-log lane that skips repos with no ADRs). A refinement step in `/work-on <ticket>`. A loop to green.

## Decisions

- The ideal is no refinement step, with `/mob-review` doing the job for a single PR. `/refine-stack` exists for the whole-stack view that a per-PR review cannot have.
- The changeset runs from the base of the bottom PR of the stack to the top `HEAD`. For a stack of one, it is the PR's own diff against its base.
- Red means `worse` or `mixed`. Green means `better` or `no change`: the user wants each dimension that the stack moves to be better.
- A red lane plans steps only for its `worse` and `mixed` changes, and keeps the changes that are already better.
- The five lanes are Module shape, Coupling, Pattern fit, Complexity, and Testability. Complexity uses the `/code-simplify` lens (its Step 3 list). The other four use the `/codebase-design` vocabulary and the deletion test, plus the yardstick principles of their dimension.
- The yardstick table moves out of `/visualise-pr` into one shared `DIMENSIONS.md` that both skills read: so the meaning of each dimension stays the same. This is the only edit to `/visualise-pr`.
- A lane can read any file at head, not only the diff: the eval found duplicates and placement problems in files that the diff does not touch.
- A lane judges the whole change against base. A defect on one changed line is out of lane, because it is the job of `/mob-review`.
- The steps go into the plan of the top branch, and `/build` runs them there. Each step is a commit on the top branch. The refactor lands at the top of the stack, not in the lower PRs.
- No stop and no HTML report: ticket to PR with no breaks.
- It is the last step of the `/work-on` map playbook, once the map is done, before the `/retro` offer. `/work-on <ticket>` does not change.
- It is model-invocable, with no `disable-model-invocation`, because the map playbook calls it.
- The name is `/refine-stack`. It replaces the dropped `/refine-pr` and `/mob-refactor` drafts.

## Acceptance criteria

- [ ] **A.** Run `/refine-stack` on the top branch of a stack of three PRs → the lanes judge the changeset from the base of the bottom PR to the top `HEAD`.
- [ ] **B.** Run `/refine-stack` on a single PR → the lanes judge the PR's diff against its own base.
- [ ] **C.** Run `/refine-stack` → it sends five lanes in one message, one for each dimension.
- [ ] **D.** Read the brief of the Complexity lane → it holds the `/code-simplify` lens, the `DIMENSIONS.md` row for Complexity, the base, and the head.
- [ ] **E.** Read the brief of a Module shape, Coupling, Pattern fit, or Testability lane → it holds the `/codebase-design` lens, the deletion test, and the `DIMENSIONS.md` row for that dimension.
- [ ] **F.** A lane judges its dimension `better` or `no change` → it returns no steps.
- [ ] **G.** A lane judges its dimension `worse` or `mixed` → it returns steps for its `worse` and `mixed` changes only, and each step names a whole-change problem against base, not a defect on one changed line.
- [ ] **H.** A lane finds a problem in a file that the changeset does not touch, such as a duplicate → its step names that file.
- [ ] **I.** Let `/refine-stack` finish with at least one red lane → the steps are in the top branch's plan, the plan passes `check_plan.py`, `/build` ran them with no stop, and each step is a commit on the top branch.
- [ ] **J.** Let `/refine-stack` finish with five green lanes → it adds no step, runs no `/build`, and says all five dimensions are green.
- [ ] **K.** Read `/visualise-pr` and `/refine-stack` → both read the yardstick from `DIMENSIONS.md`, and `/visualise-pr` holds no copy of the table.
- [ ] **L.** Read the `/work-on` map playbook → `/refine-stack` runs once on the top branch when the map is done, before the `/retro` offer, with no stop. The new-ticket playbook does not name it.
- [ ] **M.** Read the `/refine-stack` frontmatter → it has no `disable-model-invocation`.
