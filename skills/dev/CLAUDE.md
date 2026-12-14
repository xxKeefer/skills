# Dev

Ten commands from idea to PR, and sixteen skills that a command calls. Each one is also callable on its own.

- A command calls only the dev skills below and the `primitives` skills, and reads no other shared file. Copy a rule in, or leave it out. Every domain needs `primitives`, so dev can use `/write-report`.
- The skills are `create-pr`, `qa-screenshots`, `review-pr`, `resolve-feedback`, `fix`, `diagnose`, `loop-until`, `refine-ticket`, `scope`, `interrogate`, `checkpoint`, `verify`, `why`, `tidy-up`, `visualise-pr`, and `provide-feedback`. `review-pr` reads `review` and calls `refine`, `resolve-feedback` calls `refine`, `fix` calls `diagnose`, and `spec` calls `refine-ticket` and `scope`, and `visualise-pr` calls `refine` and `/write-report`, and its prompt runs `resolve-feedback` or `provide-feedback`. A skill that another skill calls must not set `disable-model-invocation`, so `refine` does not set it.
- A command or skill holds at most 60 lines. Over the limit, cut steps until it fits.
- `spec` and `plan` ask one question at a time until no gap and no follow-up is left. A gap that the user dismisses is closed. `build` never asks: a gap that it finds means the spec or the plan failed, and it reports which.
- A command never changes, drops, or rewords a spec AC. If one looks wrong, it asks.
- `run` and `review-pr` run other commands by a `Read` of their `SKILL.md`, because a user-invoked command cannot be called by the agent.
- Every command except `refine` is user-invoked: `disable-model-invocation: true`.
- A spec or a plan has three homes: the repo tracker (`CLAUDE.md` or `AGENTS.md` names it, such as GitHub issues and PRs), the work protocol (Jira or another tracker that the user's instructions name), and local (`~/studio/.ai/<project>/`). A command writes to the first one that the instructions name, else local. A command never assumes a tracker. Every other command takes a plan location and does not care which home it is.
