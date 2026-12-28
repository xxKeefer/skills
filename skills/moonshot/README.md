# Moonshot

Radical prompts that probably cost many tokens. Run one on purpose, when the normal skill is not
enough.

## Skills

| Skill | Purpose |
|---|---|
| `/prove-or-prune` | Turn agent-facing prose into checks, then delete the text that fails a blinded ablation eval |
| `/radical-refactor` | Scrap a mediocre solution and implement the elegant one |

## Installation

```json
{
  "enabledPlugins": {
    "moonshot@xxkeefer-skills": true
  }
}
```

Requires `primitives@xxkeefer-skills`.
