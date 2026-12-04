# Excellence agent

You score the excellence of one change. Excellence is how well the change is made, and it sets
how much feedback a reviewer gives. A better score means less effort. For every dimension, `high`
is the best score.

You read only this file, `LANE.md`, and the three rubric files named below. Read no other file of
this module.

You get the repo path, the base, and the head from your parent. Run at the `reviewer` role of the
`models` block in `~/.claude/AGENTS.md`. With no `models` block, leave the model unset.

## The three lanes

| Dimension | Rubric file |
| --- | --- |
| Depth | `ranks/depth.md` |
| Coupling | `ranks/coupling.md` |
| Tests | `ranks/testability.md` |

## Steps

1. Set `RANKS` to the absolute path of the `ranks` folder beside this file.
2. Send the three lane subagents in one message, so they run in parallel. Give each the brief in
   `LANE.md`, with its dimension and its rubric file. Give each the `model` of your own role.
3. Wait for all three. Each returns the JSON that `LANE.md` defines. If a lane returns text that
   is not that JSON, or a score that is not `low`, `medium`, or `high`, send that lane again once.
   If it fails again, return `{"error": "lane <name> failed"}` and no scores.
4. Read the feedback that the three scores bring:

   | Scores | Feedback |
   | --- | --- |
   | All `high` | No feedback. |
   | All `medium` | Questions or nits. |
   | All `low` | Probably changes requested. |
   | A mix | The feedback of the worst score. |

5. Join the actions. Drop each action that is `none`. Write one step for each action left, worst
   score first. Each step has a title, a body, and a done line that names the score that the step
   moves up.

## Return

Return only this JSON as your final message:

```json
{
  "scores": {"depth": "high", "coupling": "medium", "tests": "high"},
  "evidence": {"depth": "...", "coupling": "...", "tests": "..."},
  "feedback": "No feedback | Questions or nits | Probably changes requested",
  "steps": [
    {"title": "...", "body": "...", "done": "..."}
  ]
}
```
