# Primitives

Foundational skills that other domains compose. Always install this domain.

## Skills

| Skill | Purpose |
|---|---|
| `/grill` | Relentless questioning until shared understanding is reached |
| `/write-to-file` | Write output files to the place that the artifact strategy names (local, github, vault, or project), for later `@`-reference |
| `/write-report` | Write an HTML report that reads like a walkthrough: a timeline of sections on the left, before and after pictures, and controls that build a prompt to copy. A section with nothing to act on says why. A re-run adds a run to the same file, or replaces the latest run |
| `/look-up` | Fetch and ingest resources (files, web, tracker tickets, wiki pages) |
| `/explain` | Layered what/how/why explanation of any target |
| `/show-me` | Show a topic or a diff as the smallest visual that makes the point |
| `/update-plan` | Update a plan doc in place with current progress |
| `/do-next` | Cold-start from a plan doc and execute the next step |
| `/checkpoint` | Stop at a safe point: one `wip:` commit and a resume note in the plan |
| `/brief` | Write a cold-start prompt that hands one piece of work to a fresh agent, and copy it to the clipboard |
| `/sitrep` | Show the open decisions, the choices made alone, the skipped steps, and the follow-ups of a plan |
| `/tabular-analysis` | Compare concepts in a markdown table with the user's exact columns, one row each |
| `/discover-vault-directory` | Find a folder in the Obsidian vault by glob and marker files |

## Installation

```json
{
  "enabledPlugins": {
    "primitives@xxkeefer-skills": true
  }
}
```

This domain is a prerequisite for all other domains in the marketplace.
