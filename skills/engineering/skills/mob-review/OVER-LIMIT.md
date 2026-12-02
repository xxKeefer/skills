# Over the size limit

Step 1 reads this file when its `size:` line says `over limit`.

Read `git diff --stat --merge-base "$BASE" HEAD` and the commit subjects, and write two lines for
the report:

- **Split:** the slices, bottom to top, each with its files and the slice it depends on. Each slice
  is vertical: once it merges, a user can exercise it end to end. A pure refactor of code that
  already ships can sit at the bottom. Independent slices are separate PRs, not a stack. When the
  diff is one atomic change, such as a mechanical rename, say `none: one atomic change`.
- **Concerns:** the unrelated concerns that the diff bundles, such as a refactor and a feature, or
  `none`.
