---
name: run
description: Take a spec through plan, build, and refine to a pushed draft PR, under the repo's and the tracker's own rules.
argument-hint: "<spec location | ticket key | plan location>"
disable-model-invocation: true
---

# Run

Take one spec to a draft PR. `$SKILL_DIR` is this skill's base directory. To run a dev command, read `$SKILL_DIR/../<command>/SKILL.md` in full and follow it. Never change, drop, or reword a spec AC. If one looks wrong, ask the user.

## Stops

Stop only at these points. Between them, run with no input from the user.

- **Scope.** `scope` gives SPLIT or CLARIFY.
- **Plan.** A gap question from `plan`, and one yes to the finished plan.
- **Decision.** A gap that `build`, `review`, or `refine` records with no option that has a reason to pick it, or an `interrogate` finding with no clear fix.
- **Pause.** An action that another person reads: mark the PR ready, merge, post a comment, or write a ticket. A push to this branch and a draft PR are not stops.

At each stop, run `checkpoint`, and add the stop and the next step to the plan's Progress. End with one line: `<stop>: <what the user must do>. Continue: /dev:run <plan location>`.

## Steps

1. **Read the input.** A spec file, or a ticket whose description holds lettered ACs: start at step 2. A ticket whose ACs only point at sub-issues is a parent: run steps 2 to 10 for each sub-issue in order, each with its own plan stop. Base each branch on the default branch, and open one PR for each through `create-pr`. Stack a branch on the one below it only when it cannot build without that branch's unmerged code. Keep the stops as they are. A plan: read its Progress and start at the first step that is not done. A spec with no lettered ACs: stop, and say to run `/dev:spec` first.
2. **Read the protocol.** Read the user's instructions, the repo's `CLAUDE.md` and `AGENTS.md`, each convention skill or doc that they name, and the tracker notes that the user's instructions name. Get each of these, and keep the source of each:
   - the ticket key and the tracker, with its to-do, in-progress, and review states
   - the branch name, the worktree folder, and the commit message format
   - the PR title format and the PR template
   - the check commands, and each check that needs a yes before it runs
   - where a plan goes

   A rule that the repo or the user names wins over a dev default. A rule that nothing names keeps the dev default.
3. **Scope.** Run `scope` on the spec. SCOPED: go on. SPLIT or CLARIFY: stop with the verdict. Hold its points question for the plan stop.
4. **Plan.** Run `plan` on the spec. Write the protocol from step 2 into the plan's Context. Stop for one yes to the plan, and to the points write if `scope` has one.
5. **Move the ticket.** If the ticket is in a to-do state, move it to the in-progress state, with the tracker's own transition. Leave a ticket that is further along. Say in one line what you did.
6. **Refine the plan.** Run `refine` on the plan.
7. **Build.** Run `build` on the plan, from its worktree. Each commit uses the commit format, and each check is a check command from the plan. Never run a check that needs a yes.
8. **Review.** Run `review` on the branch. It fixes each proven finding with `fix`.
9. **Refine the code.** Run `refine` on the branch. If Damage scores worst, run `interrogate` on the branch, fix each proven finding with `fix`, and run `refine` once more.
10. **Ship.** Run `ship` on the plan. On a go, it runs `create-pr`, with the PR title format, the template, and the ticket link from the plan. Stop before step 4 of `ship`.
11. **Report.** Give the PR link, the QA list from `build`, the `review` findings and fixes, the scores and safety fact from `refine`, any `interrogate` findings, and each decision that you took. Name the ticket's review state, and say that the move waits until the user marks the PR ready.
12. **Offer a retro.** End with one line: `Retro on this run: /dev:retro`. Never run it unasked.

Done when the branch has a draft PR, the ticket is in progress or further along, and the user has the report and the retro offer, or the run is at a stop with its continue line.
