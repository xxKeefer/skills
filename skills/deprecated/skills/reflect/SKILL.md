---
name: reflect
description: Fill the reflect section of any journal file, fix its prev/next links, bubble up themes, and carry forward open items.
disable-model-invocation: true
deprecated: 2026-11-30
---

# Reflect

File-agnostic reflection and maintenance tool. Three jobs: fill reflections, fix links, surface
carry-forward items.

## Step 1: Parse Input

`<user-input>` determines the target file:

| Argument | Target |
|---|---|
| (none) | Today's daily file |
| `yesterday` | Yesterday's daily file |
| `DD-MM-YYYY` | Specific daily file for that date |
| `week` | Current week file |
| `month` | Current month file |
| `year` | Current year file |
| A file path | That specific file |

Find the journal directory with `/discover-vault-directory * holding occasions.md`. Then find
the target file. Journal files are named `YYYY-wkNN-day.md`, `YYYY-wkNN-week.md`, `YYYY-MM-mon.md`,
and `YYYY.md`. If the file doesn't exist:

> No file found for {target}. Want me to create a minimal one?

Read the file. Check if the Reflect section is already filled -- if so:

> Reflection already exists for {target}. Update it, or leave it?

## Step 2: Fill Reflection

Walk through the reflect sections conversationally. Adapt to the file level.

### For daily files

Ask each section one at a time:

> What did you learn today?

> What's carrying into tomorrow?

> Any friction -- things that slowed you down or felt harder than they should?

Listen and record. Don't interrogate -- this should feel like a quick debrief.

The daily reflect is four top-level bullets: learned, friction, next, and notes. Write each answer
as a tab-indented bullet under its bullet, in place of the backtick placeholder. Ask nothing for
notes, and leave its placeholder when the user adds nothing.

A Sunday daily also has `## 🗓️ Weekly Reflect`. After the daily questions, fill it as the
reflect of this week's weekly file, by the steps for weekly files below. Write it in the Sunday
daily, under `## 🗓️ Weekly Reflect`, as three top-level bullets: went well, friction, and next.
Write each answer as a tab-indented bullet under its bullet, in place of the backtick placeholder.

### For weekly/monthly/yearly files

For a weekly file, first read the `## 🗓️ Weekly Reflect` section of that week's Sunday daily.
When it has text, copy the text of each bullet into the weekly file's `## 🤔 Reflect`, under the
`###` heading of the same name, and show it as the start of the reflect. Then ask the one round below.

These are retrospective. Read the child files' reflect sections first, then present a summary:

> Here's what came up across your {dailies/weeklies/monthlies}:
> - Went well (weekly files and up only): {patterns}
> - Friction: {patterns}
> - What's next: {recurring themes}
>
> Anything to add or adjust?

One round of input, then write.

## Step 3: Write Reflection

Update the target file's reflect section with the conversation output. Match the format of
the file's template in [templates/](../../templates/).

Preserve all existing content in the file. Only write to the Reflect section (and Insights
for monthly files if applicable, and `## 🗓️ Weekly Reflect` in a Sunday daily).

## Step 4: Fix Links

Scan the target file's frontmatter `prev` and `next` fields. Check whether the linked files
actually exist in the journal directory.

- If `prev` points to a non-existent file, find the nearest existing sibling before it and
  update the link
- If `next` points to a non-existent file, find the nearest existing sibling after it and
  update the link
- Also update the reciprocal link in the sibling file (their `next`/`prev` should point back)

This handles date gaps -- if you skip days or weeks, links stay navigable.

Report fixes silently unless the user passed `--verbose` or similar. Just fix them.

## Step 5: Bubble Up Themes

Check if the target file has a parent (via the `up` frontmatter field). If so, read sibling
files at the same level and look for recurring themes:

- Friction points mentioned in 2+ siblings
- Ideas or topics appearing across multiple files
- "What is next" items that keep reappearing without being addressed

If patterns are found, suggest updating the parent file:

> These themes came up across multiple {days/weeks/months}:
> - {theme}
>
> Want me to add them to the {weekly/monthly/yearly} file's insights or reflect?

If nothing recurs, skip silently.

## Step 6: Carry Forward

Scan the target file and its siblings for open items. If you find any, follow **Carry-forward**
in [CASCADE.md](../../CASCADE.md). Show the source file after each item: `{item} (from {file})`.

## Step 7: Done

> **{target}** reflected. {link fixes if any}. {carry-forward count if any}.
