# dev

Eight self-contained commands. Type `/dev:<name>`.

| Command | Does |
| --- | --- |
| `spec` | Turn a ticket or an idea into a confirmed spec with lettered ACs. |
| `plan` | Turn a spec or a ticket into vertical steps, one worktree for each ticket. |
| `build` | Run the plan test-first, then loop test and review until the branch is ready. |
| `test` | Prove a change works. A bug gets a failing test first. |
| `refine` | Loop on a plan or built code until six counted dimensions pass. Resolves feedback too. |
| `review` | Review a branch or a PR diff. Ranked findings, no praise. |
| `webperf` | Measure a page, fix one bottleneck, measure again, keep or revert. |
| `ship` | Check that the branch is ready, then open a draft PR. |

Flow: `spec`, `plan`, `refine` on the plan, `build`, `refine` on the code, `ship`. Run `refine` again when feedback arrives.
