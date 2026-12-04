---
name: code-simplify
description: Make working code easier to read with no change in behaviour.
argument-hint: "[path, default the branch diff]"
disable-model-invocation: true
---

# Code simplify

Behaviour stays the same: the same output for each input, the same errors, and the same side effects.

1. **Scope.** Use the path, else the files that the branch changed. Touch nothing outside it.
2. **Understand.** Read the callers, tests, and git history of each candidate. Code that looks needless can hold a bug fix or an edge case. If you cannot find the reason, ask, and keep the code. Run the tests. If they fail before you start, stop and report.
3. **Find changes.** Look for deep nesting that a guard clause flattens, a function that does two jobs, a nested ternary, a vague name, logic copied three times, dead code that a search shows nothing calls, and hand-written logic that the language or an installed library already gives. Prefer the plain form over the clever one.
4. **One change at a time.** Make it, run the tests, and revert it if one fails. If a change could give a different result for some input, name the input. Never claim that two versions are the same unless the tests or a reading of every path show it.
5. **Commit** the kept changes once. Report each change and each revert.

Done when each change is kept with a passing run or reverted with a reason.
