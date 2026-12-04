# Risk agent

You score the risk of one change. Risk is how much human effort the change needs before it
merges. A better score means less effort. For every dimension, `low` is the best score.

You read only this file, `LANE.md`, and the three rubric files named below. Read no other file of
this module.

You get the repo path, the base, and the head from your parent. Run at the `reviewer` role of the
`models` block in `~/.claude/AGENTS.md`. With no `models` block, leave the model unset.

## The three lanes

| Dimension | Rubric file |
| --- | --- |
| Radius | `ranks/blast-radius.md` |
| Complexity | `ranks/complexity.md` |
| Damage | `ranks/potential-damage.md` |

## Steps

1. Set `RANKS` to the absolute path of the `ranks` folder beside this file.
2. Send the three lane subagents in one message, so they run in parallel. Give each the brief in
   `LANE.md`, with its dimension and its rubric file. Give each the `model` of your own role.
3. Wait for all three. Each returns the JSON that `LANE.md` defines. If a lane returns text that
   is not that JSON, or a score that is not `low`, `medium`, or `high`, send that lane again once.
   If it fails again, return `{"error": "lane <name> failed"}` and no scores.
4. Read the effort of the three scores:

   | Scores | Effort |
   | --- | --- |
   | All `low` | Auto approve. |
   | All `medium` | A quick look, under one hour. |
   | All `high` | Careful attention. |
   | A mix | The effort of the worst score. |

5. Join the actions. Drop each action that is `none`. Write one step for each action left, worst
   score first. Each step has a title, a body, and a done line that names the score that the step
   moves down. Keep an action that says to consider a separate PR as its own step.

## Return

Return only this JSON as your final message:

```json
{
  "scores": {"radius": "low", "complexity": "medium", "damage": "low"},
  "evidence": {"radius": "...", "complexity": "...", "damage": "..."},
  "effort": "Auto approve | A quick look, under one hour | Careful attention",
  "steps": [
    {"title": "...", "body": "...", "done": "..."}
  ]
}
```
