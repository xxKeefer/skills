---
name: retro
description: Read a session, find what slowed or misled the agent, propose each fix in one table, then apply the approved rows.
argument-hint: "[session id | transcript path]"
disable-model-invocation: true
---

# Retro

Ask one question of the session: what change to the setup would have made it faster, or right the first time? `$SKILL_DIR` is this skill's base directory. The dev skills live in `$SKILL_DIR/..`.

1. **Read.** Take the session id or transcript path, else the current session. Read each user message, each tool call and its result, each correction, and each retry. Read the instructions that the session loaded, and the plan's Progress if a plan exists.
2. **Find.** Look for each kind below. Back each finding with a moment in the session: a turn, a tool call, or the user's words. No moment, no finding.

   | Kind | Look for |
   | --- | --- |
   | Skill gap | The user or the agent did by hand a step that a dev skill could own. |
   | Skill misfire | A dev skill step misled the agent, ran in the wrong order, or contradicted another skill. |
   | Bad choice | A choice in Progress that the result shows was wrong. |
   | Check | A mistake that a hook, a lint rule, or a test could catch. A rule that a check can enforce gets a check, not a sentence. |
   | Navigation | The agent took long to find a file or a fact that one pointer would give. |
   | Bloat | A line in the instructions that changes no behaviour. |
   | Access | A fact that the agent needed and could not reach. |

3. **Route.** Give each finding one target:
   - a dev skill: an edit in `$SKILL_DIR/..`
   - the user's own instructions: an edit after a yes
   - the session's repo, its `CLAUDE.md`, `AGENTS.md`, hooks, or lint: report only, since other people own it
   - a tool or access to add: report only
4. **Propose.** Print one table, costliest first, numbered from 1: `#`, Kind, Target, Proposal (one or two lines), Evidence (the moment, in a few words). Ask once: "Name the rows to apply. A row you do not name is dropped."
5. **Apply.**
   - Make a new worktree of the repo that holds `$SKILL_DIR`, on a branch `retro/<date>-<topic>` off the default branch. Never edit the main checkout.
   - Make each dev skill edit there. Keep each skill at 60 lines or fewer. Bump the minor version in the plugin's `plugin.json`, and add a row to its `README.md` for a new skill.
   - Write each edit in general words: no name of a person, employer, client, or repo, and no key or URL. The specifics stay in the table.
   - Run the repo's hooks, and fix each failure. Make one commit, and run `create-pr`.
   - Make each edit to the user's own instructions in place, with no commit.
6. **Report.** Give the rows applied and dropped, the PR link, and each file outside the repo that changed.

Done when each approved row is applied, the dev edits are in a draft PR, and the user has the report.
