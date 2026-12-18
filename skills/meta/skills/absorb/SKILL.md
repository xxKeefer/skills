---
name: absorb
description: Read a corpus about agentic work, sort each idea in it as adopt, adapt, or ignore against the skill suite, and show the result as a report with a radar chart. Use when the user says "absorb", or points at a conversation, an article, or a repo and asks what the skills can learn from it.
argument-hint: "<corpus: files, URLs, pasted text, or a repo> [skill or domain]"
---

# Absorb

Find what a corpus can teach the skill suite. An idea is one practice that the corpus claims or shows, such as "split work into commits, not PRs". Judge each idea against the suite as it is, and change nothing until the user picks.

| Verdict | When |
| --- | --- |
| **Adopt** | No skill or rule covers the idea, and it fits the suite as it is. |
| **Adapt** | The idea fits only with a change, such as a tool name made into a tool role, or a skill covers part of it. |
| **Ignore** | A skill or rule already covers it, it breaks a stated rule or ADR, or it is not about agentic work. |

1. **Read.** Ingest the corpus with `/look-up`. Read the suite: the repo's skills when the working directory is a skills repo, else the user's instructions, rules, and installed skills. With a skill or a domain in the argument, judge against that part only. Read the suite's own rules too, such as its `CLAUDE.md`, its glossary, and its ADRs, since an idea that breaks one is an ignore.
2. **Extract.** List each idea, with where the corpus says it, as a quote of 25 words or less. Merge ideas that say the same thing. Leave out a joke, an opinion with no practice in it, and a fact about one person or one team.
3. **Match.** For each idea, find the closest skill, rule, or memory, with its `file:line`, or say that none exists. With more than 10 ideas, start one explorer subagent for each group of about 5, in one message. Each gets its ideas and read access to the suite, and returns the closest match and the text that it holds.
4. **Judge.** Give each idea one verdict from the table, with a reason that cites the match. An adopt or an adapt names the skill to change, or a new skill, and the edit as a diff. Do not take a corpus claim as proven: when the corpus disagrees with itself, say so in the reason.
5. **Report.** Run `/write-report` with `kind` `absorb`, a kebab-case key from the corpus topic, and no `skill`, so the page has no controls:
   - `answer`: the count of each verdict, and the one adopt or adapt that changes the most.
   - `visuals`: one radar with no `section`: `{"question": "Where does the corpus land?", "radar": {"levels": ["none", "few", "some", "most"], "axes": [["Adopt", "<level>"], ["Adapt", "<level>"], ["Ignore", "<level>"]]}}`. Set each level from that verdict's share of the ideas: none for 0, few under a quarter, some up to a half, most over a half.
   - `sections`: Adopt, Adapt, and Ignore, in that order. Each `badge` is its count, and each `summary` is one sentence. Adopt and Adapt have `tone` `info`. Ignore has `tone` `success`. An empty section has a `no_action` that says why.
   - `columns`: `verdict`, `where` (`mono`, the matched `file:line` or `no match`), `idea`, `source` (the quote), and `why` (`fold`, under `idea`).
   - `rows`: one for each idea. An adopt or an adapt has a `before` (the matched text, or `no match`) and one solution with an `after` (the diff). An ignore row has `fold` set to its reason in a few words.
6. **Pick.** Show the report URL, and ask which row IDs to apply. Apply only the rows that the user names, in the skills that each row names, under the repo's own rules for a skill change, such as its line limits and version bumps. Show each file that changed.

Never edit a skill before step 6. Never invent an idea that the corpus does not hold.

Done when the user has the report URL, and each row that they picked is applied, or they picked none.
