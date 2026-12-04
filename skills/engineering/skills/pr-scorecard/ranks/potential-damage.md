# Damage

Dimension: Damage. If the change is wrong, how much harm does it do, and how hard is the repair?
Low is better.

## Ask these questions

1. Revert: can one `git revert` of the change undo it, with no data left behind?
2. User effect: does the change alter what a user sees, runs, pays for, or stores?
3. Data: does it write, migrate, or delete stored data, or change a file format?
4. Trust: does it touch secrets, permissions, auth, billing, or deploy and release files?
5. Silence: if it fails, does it fail with an error, or does it give a wrong result with no error?

## Score

- `low`: yes to question 1, no to questions 2, 3, and 4. The change is docs, tests, comments, or
  a refactor with no behaviour change.
- `high`: yes to question 3 or 4, or no to question 1, or a silent failure on a path that users
  run often.
- `medium`: anything else. This includes a user effect with a clean revert and a loud failure.

## Evidence

Name the question and the file that decided the score. Example: `schema change in db/ blocks a
clean revert`.

## Action

- For `medium` or `high`, name the one guard that makes the failure loud or the revert clean. The
  guard can be a flag, a test of the failure path, a backup step, or a smaller first change.
- For `low`, the action is `none`.
