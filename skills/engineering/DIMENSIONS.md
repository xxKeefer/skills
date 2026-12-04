# Dimensions

Five fixed dimensions judge how a change moves the architecture. `visualise-pr` and `refine-stack`
read this file, so a change here changes both.

A verdict is `better`, `worse`, `mixed`, or `no change`. `worse` and `mixed` are red. `better` and
`no change` are green.

## Yardstick

Each name is a skill that sits in the `skills/` folder, beside the skill that reads this file.

| Dimension | Yardstick, as paths beside this skill |
| --- | --- |
| Module shape | `principle-minimize-reader-load`, `principle-laziness-protocol`, `principle-redesign-from-first-principles`, `codebase-design` |
| Coupling | `principle-boundary-discipline`, `principle-migrate-callers-then-delete-legacy-apis` |
| Pattern fit | `principle-model-the-domain`, `principle-type-system-discipline`, and `persona-decisions-log` as a checklist. Domain language goes here |
| Complexity | `principle-minimize-reader-load`, `principle-subtract-before-you-add`, `principle-explain-the-number` |
| Testability | `principle-test-behavior-not-implementation` |

## What each dimension asks

- Module shape: is each module deep, with a small interface over much behaviour?
- Coupling: does each module reach only across a seam, with no hidden dependency?
- Pattern fit: does the change follow the repo's patterns, ADRs, and domain language?
- Complexity: is each function no harder to read than before?
- Testability: can a test reach the behaviour through the interface?
