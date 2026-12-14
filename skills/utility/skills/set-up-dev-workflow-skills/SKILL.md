---
name: set-up-dev-workflow-skills
description: Configure this repo for the dev skills — set up its issue tracker, domain doc layout, and artifact strategy. Run once before first use of the dev skills.
disable-model-invocation: true
---

# Set Up Dev Workflow Skills

Scaffold the per-repo configuration that the dev skills assume:

- **Issue tracker** — where issues live (GitHub by default; local markdown is also supported out of the box)
- **Domain docs** — where `CONTEXT.md` and ADRs live, and the consumer rules for reading them
- **Artifacts** — the artifact strategy: where specs, plans, and reports go

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, confirm with the user, then write.

## Process

### 1. Explore

Look at the current repo to understand its starting state. Read whatever exists; don't assume:

- `git remote -v` and `.git/config` — is this a GitHub repo? Which one?
- `AGENTS.md` and `CLAUDE.md` at the repo root — does either exist? Is there already an `## Agent skills` section in either?
- `CONTEXT.md` and `CONTEXT-MAP.md` at the repo root
- `docs/adr/` and any `src/*/docs/adr/` directories
- `docs/agents/` — does this skill's prior output already exist?
- `docs/agents/personas/` — does the repo already have review lane addenda?
- `.scratch/` — sign that a local-markdown issue tracker convention is already in use

### 2. Present findings and ask

Summarise what's present and what's missing. Then walk the user through the three decisions **one at a time** — present a section, get the user's answer, then move to the next. Don't dump them all at once.

Assume the user does not know what these terms mean. Each section starts with a short explainer (what it is, why these skills need it, what changes if they pick differently). Then show the choices and the default.

**Section A — Issue tracker.**

> Explainer: The "issue tracker" is where issues live for this repo. Skills like `persona-ac-check` read from it, write to it — they need to know whether to call `gh issue create`, write a markdown file under `.scratch/`, or follow some other workflow you describe. Pick the place you actually track work for this repo.

Default posture: these skills were designed for GitHub. If a `git remote` points at GitHub, propose that. If a `git remote` points at GitLab (`gitlab.com` or a self-hosted host), propose GitLab. Otherwise (or if the user prefers), offer:

- **GitHub** — issues live in the repo's GitHub Issues (uses the `gh` CLI)
- **GitLab** — issues live in the repo's GitLab Issues (uses the [`glab`](https://gitlab.com/gitlab-org/cli) CLI)
- **Local markdown** — issues live as files under `.scratch/<feature>/` in this repo (good for solo projects or repos without a remote)
- **Obsidian Kanban** — issues live as cards on a per-project kanban board in the user's Obsidian vault (good when the repo is one of the vault's tracked project workspaces; ask the user for the board path — never guess it).
- **Other** (Jira, Linear, etc.) — ask the user to describe the workflow in one paragraph; the skill will record it as freeform prose

**Section B — Domain docs.**

> Explainer: Some skills (`improve-codebase-architecture`, `tdd`) read a `CONTEXT.md` file to learn the project's domain language, and `docs/adr/` for past architectural decisions. They need to know whether the repo has one global context or multiple (e.g. a monorepo with separate frontend/backend contexts) so they look in the right place.

Confirm the layout:

- **Single-context** — one `CONTEXT.md` + `docs/adr/` at the repo root. Most repos are this.
- **Multi-context** — `CONTEXT-MAP.md` at the root pointing to per-context `CONTEXT.md` files (typically a monorepo).

**Section C — Artifacts.**

> Explainer: Skills write specs, plans, findings, and reports. The artifact strategy says where each one goes. `/write-to-file` reads it. Once it is set, skills write only there. They never fall back to another place.

Offer the four strategies. Propose `github` for a personal repo with a GitHub remote, else `local`:

- **local** — files in `~/studio/.ai/<project>/`, outside the repo. Only this machine sees them.
- **github** — the spec is the `## Spec` section of the GitHub issue, and the plan is its `## Plan` section. Other doctypes go local.
- **vault** — files in the `artifacts/` folder of the project in the Obsidian vault. The vault syncs between machines. Ask for the project name if it differs from the folder name.
- **project** — the user describes the place for each doctype, such as a vault folder or a tracker. Ask whether local files are allowed, for all doctypes or for some.

### 3. Confirm and edit

Show the user a draft of:

- The `## Agent skills` block to add to whichever of `CLAUDE.md` / `AGENTS.md` is being edited (see step 4 for selection rules)
- The contents of `docs/agents/issue-tracker.md` and `docs/agents/domain.md`

Let them edit before writing.

### 4. Write

**Pick the file to edit:**

- If `CLAUDE.md` exists, edit it.
- Else if `AGENTS.md` exists, edit it.
- If neither exists, ask the user which one to create — don't pick for them.

Never create `AGENTS.md` when `CLAUDE.md` already exists (or vice versa) — always edit the one that's already there.

If an `## Agent skills` block already exists in the chosen file, update its contents in-place rather than appending a duplicate. Don't overwrite user edits to the surrounding sections.

The block:

```markdown
## Agent skills

### Issue tracker

[one-line summary of where issues are tracked]. See `docs/agents/issue-tracker.md`.

### Domain docs

[one-line summary of layout — "single-context" or "multi-context"]. See `docs/agents/domain.md`.

### Artifacts

Strategy: [local | github | vault | project]. [For project: the place for each doctype, and which doctypes may go local.]
```

Then write the two docs files using the seed templates in this skill folder as a starting point:

- [issue-tracker-github.md](./issue-tracker-github.md) — GitHub issue tracker
- [issue-tracker-gitlab.md](./issue-tracker-gitlab.md) — GitLab issue tracker
- [issue-tracker-local.md](./issue-tracker-local.md) — local-markdown issue tracker
- [issue-tracker-ai-local.md](./issue-tracker-ai-local.md) — local-markdown in `~/studio/.ai/<project>/`, the `local` strategy of `/write-to-file` (personal repos)
- [issue-tracker-jira.md](./issue-tracker-jira.md) — Jira via the Atlassian MCP (work repos)
- [issue-tracker-obsidian-kanban.md](./issue-tracker-obsidian-kanban.md) — Obsidian Kanban issue tracker (per-project board in the user's vault)
- [domain.md](./domain.md) — domain doc consumer rules + layout

For "other" issue trackers, write `docs/agents/issue-tracker.md` from scratch using the user's description.

**Review notes.** Write no note in this skill. Tell the user that a repo can add its own review
rules in `docs/agents/personas/<name>.md`. `/dev:review` reads each note, gives each rule to one
axis, and lets a repo rule win over an axis default. Put house style here, such as the case style
and the words to use.

### 5. Done

Tell the user the setup is complete and which dev skills will now read from these files. Mention they can edit `docs/agents/*.md` directly later — re-running this skill is only necessary if they want to switch issue trackers or restart from scratch.
