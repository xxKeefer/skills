# Dev

Eleven commands from idea to PR, and nineteen skills that a command calls. Each one is also callable on its own, except a skill with `user-invocable: false`.

- A command calls only the dev skills below and the `primitives` skills, and reads no other shared file. Copy a rule in, or leave it out. Every domain needs `primitives`, so dev can use `/write-report`.
- The skills are `create-pr`, `qa-screenshots`, `review-pr`, `resolve-feedback`, `fix`, `diagnose`, `loop-until`, `refine-ticket`, `scope`, `interrogate`, `checkpoint`, `verify`, `why`, `tidy-up`, `sync-branch`, `sync-stack`, `sharpen`, `implicit-state`, and `provide-feedback`. `review-pr` calls `refine` and `/write-report`, `implicit-state` calls `/write-report`, and its prompts run `resolve-feedback` and `provide-feedback`, `resolve-feedback` calls `refine`, `fix` calls `diagnose` and `verify`, and `spec` calls `refine-ticket` and `scope`. A skill that another skill calls must not set `disable-model-invocation`, so `refine` does not set it.
- A command or skill holds at most 60 lines. Over the limit, cut steps until it fits.
- `spec` and `plan` ask one question at a time until no gap and no follow-up is left. A gap that the user dismisses is closed. `build` never asks: a gap that it finds means the spec or the plan failed, and it reports which.
- A command never changes, drops, or rewords a spec AC. If one looks wrong, it asks.
- `sync-main` is a router that only the user can start. It holds no sync steps. It runs `sync-branch` or `sync-stack`. Both have `user-invocable: false`, so only the agent can start them. The agent cannot see the router, so both keep trigger phrases, and each one runs the other when the branch does not fit.
- `run` runs other commands by a `Read` of their `SKILL.md`, because a user-invoked command cannot be called by the agent.
- Every command except `refine` and `plan` is user-invoked: `disable-model-invocation: true`.
- A spec or a plan goes to the place that the artifact strategy names: `local`, `github`, `vault`, or `project`. `/write-to-file` finds the strategy and writes it. A command never assumes a tracker, and never falls back to another strategy. Every other command takes a plan location and does not care which strategy made it.
