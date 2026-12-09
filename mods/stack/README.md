# stack

A mod for work on a `gh stack` of pull requests.

- `/stack` shows the stack from the trunk to the top, with the CI and review state of each PR, and
  opens the same list in a pane. A cancelled run shows as `cancelled`, not `failed`. The command
  runs with no Claude turn.
- A Bash call that runs `git rebase` or `gh stack rebase` stops for a yes. The question shows the
  real stack order. A cancel denies the call, and Claude gets the stack order in the reason.
- Before a Bash call that runs `git`, the mod deletes a stale `index.lock` when no `git` process
  runs.

Needs `gh` with the `gh-stack` extension.

Test: `claude plugin test mods/stack`.
