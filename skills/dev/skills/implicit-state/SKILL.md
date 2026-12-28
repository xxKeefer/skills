---
name: implicit-state
description: Find implicit state machines and prove which invalid transitions are reachable. Use for state machines, race conditions, or impossible states.
argument-hint: "[path]"
---

# Implicit state

Change no app code. Target the argument path, else the repo.

1. **Hunt.** Find undeclared state: first flags that mutate together and state async responses write. Then nullable clusters, status strings, sentinels, call-order rules, and hand-synced copies. Search or list as skipped each module.
2. **Map.** For each machine, list variables, states, and transitions, with `file:line`.
3. **Prove.** For each invalid transition, force it with a throwaway test: retries, double calls, overlapping requests, responses out of order. Run locally against fakes, then delete the test. A traced path alone is `unproven`.
4. **Rate.** Give each state a verdict:
   - **Keep:** intended, fine implicit.
   - **Define:** intended, declare it.
   - **Forbid:** invalid and reached. Say how to remove it or make it unrepresentable, with a risk: high, medium, low.
5. **Report.** Run `/write-report`: proven transitions first, highest risk first, each with its reproduction. Then Define states, then `unproven`. Only count Keep and unreachable states.

Done when each invalid transition is proven, `unproven`, or unreachable.
