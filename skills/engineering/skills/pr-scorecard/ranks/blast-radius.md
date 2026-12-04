# Radius

Dimension: Radius. How much code and how many users does the change touch? Low is better.

## Count these facts

1. Changed files: the count from `git diff --name-only <BASE> <HEAD>`.
2. Changed lines: added plus deleted, from `git diff --shortstat`.
3. Reach: for each changed exported name, the count of files outside the diff that use it. Search
   the repo with a text search for the name.
4. Shared code: a changed file that three or more other files import counts as shared.
5. Public surface: a change to a public API, a schema, a config key, a file format, or a command
   line flag.

## Score

- `low`: 5 files or fewer, 200 lines or fewer, no shared file, no public surface, and no
  exported name with outside users.
- `high`: more than 15 files, or more than 600 lines, or a change to a public surface, or 3 or
  more shared files, or an exported name with outside users in 10 or more files.
- `medium`: anything else.

A rename or a move that keeps behaviour counts its files and its reach, not its lines.

## Evidence

Give the counts that decided the score. Example: `9 files, 310 lines, 1 shared file`.

## Action

- For `medium` or `high`, name the cut that gives the largest drop in files or reach. Examples:
  split out the public surface change, or move the shared file change to its own change.
- For `high`, add a second sentence: consider a separate PR for that cut.
- For `low`, the action is `none`.
