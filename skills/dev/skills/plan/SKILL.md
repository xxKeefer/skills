---
name: plan
description: Turn a spec or a ticket into a plan of vertical steps, in its own worktree.
argument-hint: "<ticket key(s) | parent | spec path>"
disable-model-invocation: true
---

# Plan

Turn a spec into steps that a fresh agent can run with no other context.

1. **Read.** Read the ticket or spec, its ACs, and the code that the change touches. Ask each gap or open question, one at a time, until none is left. A gap that the user dismisses is closed: record it as a decision, not a follow-up. Fold the answers into the plan. A gap that the user accepts in chat goes into the ticket's Decisions, since review reads Decisions, not the chat. Never change, drop, or reword a spec AC. If one looks wrong, ask the user.
2. **Order.** Given several tickets or a parent, plan each in build order.
3. **Worktree.** Make one branch and one git worktree for each ticket. Base it on the default branch, or on the branch below it in the stack. Reuse one that exists.
4. **Precedent.** Find the existing feature that this one is most like. Reuse it. If a step would copy its code, the first step moves that code to one shared place.
5. **Steps.** Each step is a vertical slice that a user can exercise end to end. Put the riskiest first. Each step has a `Done:` line that names its tests and the letters of the ACs that it proves. Every AC has one step. For a ticket that deletes code, order the steps from callers up to callees. No step deletes a file that a later step still imports, so each step leaves typecheck green.
6. **Tests.** Rate each AC high, medium, or low for risk (money, auth, data loss, and anything new or racy rate high). For each high or medium AC, list the test conditions: valid and invalid partitions, boundaries, each role, and the failure and empty states. Give each condition its cheapest level: unit, integration, then end to end.
7. **Gate.** Name the flag, permission, or setting that protects production, and what a user without it sees.
8. **Write.** The plan has Goal, ACs, Context (branch, worktree, gate, gates to run), Tests, Steps as `- [ ]` lines, and Progress. End the steps with Test, Review, and Push.

Where it goes: use the first home that the instructions name.
1. The repo tracker: `CLAUDE.md` or `AGENTS.md` says each ticket holds a Plan section, such as a GitHub issue. Write it there.
2. The work protocol: the user's instructions name a tracker such as Jira. Write it where the protocol says.
3. Else local: write `~/studio/.ai/<project>/plan_<key>.md`. `<project>` is the folder name of the main worktree.

Read it back.

Done when each AC has a step, each step has a `Done:` line, no gap is left, and the user has the branch, worktree, and plan location.
