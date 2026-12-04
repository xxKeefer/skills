# Tests

Dimension: Tests. Do the tests prove the changed behaviour, and do they stay stable? High is
better.

## Count these facts

1. Covered: changed behaviours, such as a branch, a rule, or an output, with a test that fails
   when the behaviour breaks. Count covered and not covered.
2. Mix: tests by level, as unit, integration, and end to end. The pyramid has many unit tests,
   fewer integration tests, and the fewest end to end tests.
3. Implementation tests: tests that check how the code works inside, not what it returns or does.
   Examples are a test of a private name, a call count of an own helper, or a snapshot of
   internal state.
4. Flaky: a test that depends on time, order, a network, a random value with no seed, or a
   shared file, with no control of it.
5. Changed tests: a test that the change deletes or loosens, such as a removed assert.

## Score

- `high`: every changed behaviour has a covering test, the mix follows the pyramid, no
  implementation test, no flaky test, and no test loosened.
- `low`: any flaky test, or half or more of the changed behaviours with no covering test, or a
  loosened test with no reason in the change.
- `medium`: anything else.

A change with no behaviour change, such as docs, scores `high`.

## Evidence

Give the counts. Example: `3 of 5 behaviours covered, 1 implementation test`.

## Action

- For `medium` or `low`, name the one test to add, or to rewrite at the behaviour level. Name the
  behaviour and the level.
- For a flaky test, the action is to remove its source of flake.
- For `high`, the action is `none`.
