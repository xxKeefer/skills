---
name: test
description: Prove a change works. A bug gets a failing test first.
argument-hint: "[bug description | behaviour to test]"
disable-model-invocation: true
---

# Test

Prove the change works. Never claim that it works from a clean launch alone.

Pick the first row that fits:

| State | Do |
| --- | --- |
| A bug is described | Write a test that reproduces it. Run it and see it fail. Fix the bug. See it pass. |
| A behaviour is named | Write the tests for its conditions at the cheapest level that proves each one. |
| The branch changes behaviour that no test covers | Find the gaps in the diff. Test each one first, red, then green. |
| The branch is built and its tests pass | Write the manual checklist and run what you can. |

For the checklist: write one line for each AC, `do X, expect Y`. Add the sad path for any form or field: empty, too long, wrong type, double submit, and a user without permission. If the app has a UI and a browser tool is installed, drive it and keep a screenshot for each line. Otherwise list the lines for the user.

Take each expected value from the spec, never from the code under test.

Done when every changed behaviour has a passing test, and the user has the checklist with a pass or fail for each line, or a note that the line needs their eyes.
