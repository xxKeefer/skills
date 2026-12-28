---
name: write-report
description: >
  Write an HTML report that reads like a walkthrough: a timeline on the left, the answer first,
  then one section for each topic, with rows whose controls build a prompt. A re-run adds a run to
  the same file. Use when a skill or the user needs an HTML report.
---

# Write Report

A report is one HTML file: [`template.html`](template.html) plus one JSON block that holds every
run. The page builds itself from the JSON, so a re-run changes only the JSON. The page follows the
brand in [`brand.md`](brand.md): its palette in light and dark mode, its fonts, and Phosphor icons.

Write every sentence in the report in Simplified Technical English. Read [`STE.md`](../../STE.md)
and [`PLAIN.md`](../../PLAIN.md) before you write, and follow every rule in them.

## Input

The caller gives these:

- `kind`: a short slug for the type of report, such as `review`, `split`, or `qa`.
- `key`: optional. Without it, Step 1 finds it.
- `title`: the report title.
- `skill`: the skill that the prompt runs, with its plugin prefix, such as
  `/dev:resolve-feedback`. Without it, the report has no controls and no prompt
  section. The row chips still work.
- The run: its title, `head`, `meta`, `answer`, `sections`, `visuals`, `columns`, and `rows`.

## Step 1: Find the path

1. Find `<KEY>`: the ticket key, else `pr-<n>`, else the current branch name with each `/`
   changed to `-`. Outside a git repo, use a kebab-case slug of the topic.
2. Name the file `<kind>_<KEY>.html`. This name replaces the `/write-to-file` naming pattern.
3. Find the folder by the `/write-to-file` folder rule for doctype `report`. When the user's
   instructions give one folder per ticket, use `<KEY>` for it.
4. If the file exists, read it. This run is a re-run, or it replaces the latest run. See **Replace**.

**Done when:** you have the absolute path, and you know if the file exists.

## Step 2: Build the run JSON

Write the run JSON to a temp file. It holds the top fields and one `run` object, with no `run`
number. The script in Step 3 adds the run number, `path`, `date`, and row IDs. The JSON has this
shape:

```json
{
  "title": "Review of PR #456",
  "skill": "/dev:provide-feedback",
  "run": {
    "title": "Panel run",
    "head": "4f2c9e1",
    "meta": { "PR": "#456", "Base": "main" },
    "answer": "Two issues block the merge. Tick the replies to post, then copy the prompt.",
    "sections": [{ "name": "Correctness", "badge": "poor", "tone": "danger", "summary": "One silent failure." }],
    "visuals": [
      {
        "question": "How many findings does each tier hold?",
        "bars": [["Blocker", 2], ["Major", 3]]
      },
      {
        "question": "Which lanes ran?",
        "fold": true,
        "table": { "columns": ["Lane", "Findings"], "rows": [["correctness", "2"]] }
      },
      {
        "question": "Which modules call the cart?",
        "mermaid": "flowchart LR\n  A[checkout] --> B[cart]"
      }
    ],
    "columns": [
      { "key": "tier", "label": "Tier" },
      { "key": "where", "label": "Where", "mono": true },
      { "key": "issue", "label": "Issue" },
      { "key": "draft", "label": "Draft reply", "fold": true }
    ],
    "rows": [
      {
        "section": "Correctness",
        "title": "A failed fetch shows a stale total",
        "cells": { "tier": "Blocker", "where": "src/cart.ts:42", "issue": "...", "draft": "..." },
        "before": { "question": "Before", "code": "  total = clientSum(cart)" },
        "solutions": [
          { "title": "Fail loudly", "how": "Show an error.", "after": { "question": "After", "code": "- total = clientSum(cart)\n+ showError()" } }
        ],
        "controls": [
          { "key": "pick", "label": "Your pick", "kind": "choice", "note": "Note for this pick" },
          { "key": "reply", "label": "Your reply", "kind": "ticks", "options": ["reply", "resolve"], "note": "Reply", "draft": "Fixed in 4f2c9e1." }
        ],
        "visuals": [
          {
            "question": "How does the total go wrong?",
            "mermaid": "sequenceDiagram\n  User->>Cart: add item\n  Cart-->>User: old total"
          }
        ]
      }
    ]
  }
}
```

Follow these rules:

- **Runs.** The script gives a new file one run, number 1. On a re-run, it gives the new run the
  highest earlier `run` plus 1, puts it first, and keeps each earlier run exactly as it is. It
  never drops a run. The page shows the latest run open, and each earlier run in a closed fold.
- **Replace.** When a part of the latest run was not ready, such as a late score, write the report
  without it, then run the script with `--replace-latest` when it arrives. Give the whole run again.
  The new run takes the place of the latest run, with its number and its date, unless you give a
  `date`. A row with the same `section` and `title` (with no `title`, the same `cells`) keeps its
  ID, and a new row gets the next free number. Earlier runs do not change. Use it only for the same
  `head`. The page saves no pick, so tell the user to reload the page before they pick.
- **Head.** `head` is the commit that the run looked at. The caller gives it, else use
  `git rev-parse --short HEAD`. Two runs can have the same head.
- **Top fields.** Set `title` and `skill` from this call. The script sets `path` to the absolute
  path from Step 1, and the prompt names it.
- **Date.** The script sets `date` to today when the run has none.
- **Answer.** One or two sentences: the verdict, and what the user does next.
- **Visuals.** The user decides from the picture, not from the text. A run with rows needs at
  least one visual with no `fold`, before the rows, and `check_report.py` fails a run without
  one. Each visual answers one question. Write that question in `question`. Leave out a visual
  that answers no question that the user has. Use one of these types:
  - `mermaid` for graphs and flows.
  - `bars` for counts, as `[label, count]` pairs.
  - `table` for a small table of plain text.
  - `code` for a short excerpt. A line that starts with `+` or `-` shows as a diff line.
  - `radar` for scores on a few axes, as `{"levels": ["poor", "ok", "good"], "axes": [["Radius", "ok"]]}`.
    The levels go low to high: the lowest is one notch from the centre, and the highest is outside.
    A radar visual with no `section` goes in the hero beside the answer, and a click on an axis
    name opens the section of the same name.
  - `html` for inline SVG or hand-made CSS, when no other type fits. Tailwind classes work. The
    page is an off-white sheet: use `text-ink` for text, `bg-code` for a panel, `border-rule`
    for a hairline, and `accent` for the purple accent. Use `danger` (red), `warning` (yellow),
    `info` (blue), and `success` (green) only for the meanings in **Tones**.
- **Row visuals.** A row can have its own `visuals` list, with the same types and rules. The card
  shows them after the body of its first long cell. Use a row visual when a picture of that one
  item helps the user decide, such as how a defect happens or what a fix changes. Put the visuals
  for the whole run, such as counts by tier, in the run `visuals`. Do not put a row visual in the
  run `visuals`.
- **Sections.** A section is one topic, such as a review axis, a domain, or a tier. The timeline on
  the left lists each section with its rows, scrolls to one on a click, and marks the one in view.
  Give `sections` in the run, in reading order, each with a `name`, and optional `badge`, `tone`
  (`danger`, `warning`, `info`, `success`), and one-sentence `summary`. Set `section` on each row
  and on each visual that belongs to one. A visual with no `section` goes in the overview at the
  top. When the caller gives no sections, choose them yourself from the content, with no question.
  A row with no `section` goes in a last section named Findings.
- **No action.** A section with no row shows its `no_action` text, in a neutral tone. Set the
  optional string `no_action` to the reason that there is nothing to act on, such as "The split
  costs more than it saves." `check_report.py` fails the latest run when a section has a `badge`, a
  `tone` that is not `success`, no row, and no `no_action`. A visual is not a reason, and a missing
  `tone` is not `success`. The green line "Nothing to act on here." shows only when the `tone` is
  `success` or the section has no `badge`. For a part that is still running, set the `badge` to
  `pending`, the `tone` to `info`, and `no_action` to what the section waits for.
- **Fold.** Set `fold` on a visual that the user checks only sometimes, such as a long table.
  The page then shows only its question, and a click opens it. Do not fold a `mermaid` visual,
  because Mermaid can draw a closed graph at the wrong size.
- **Rows.** Give one row to each item that the user can act on. The script gives each row with no
  `id` the ID `r<run>.<n>`, with `<n>` from 1 in row order, such as `r2.3`. `columns` gives each
  `key` and `label`. Set `mono` for code, such as `file:line`. Set `fold` for long text, such as
  a draft reply. `cells` maps each column key to plain text, with the links in **Links**. Keep
  each cell that has no `fold` to about 25 words, and move the rest into a column with `fold`.
  A column with `fold` can also set `under` to the `key` of a column that shows with its label, such
  as `{"key": "repro", "label": "How to reproduce", "fold": true, "under": "why"}`. The closed fold
  then sits directly below that cell. When that cell is empty, the fold goes with the other folded cells.
- **Links.** Write each PR and each tracker issue as a link, `[#456](https://…)` or
  `[ABC-12](https://…)`, in `meta`, `answer`, cells, and `table` cells. Get a PR URL from the code
  host, such as the `url` field of `gh pr view <n> --json url`. Build an issue URL from the URL
  form in the tracker notes of the `## Tools on this machine` block. When you cannot find a URL,
  write plain text. A file link in the editor has the form `zed://file/<abs path>:<line>`. A file
  link on the code host names the run's `head` commit, not a branch, such as
  `<repo url>/blob/<head sha>/<path>#L12-L14`, so the link stays correct after a new push. A
  link to a line in a GitHub PR's diff has the form
  `<pr url>/files#diff-<sha256 of the path>R<line>`. Get the hash with
  `printf %s '<path>' | shasum -a 256`, where `<path>` starts at the repo root. Use `L` in place of
  `R` for a deleted line, and leave out `R<line>` when the diff does not show the line. One cell can
  hold two links, such as `[a.ts:3](zed://…) · [PR](https://…)`. The
  page shows a link only for a `https://`, `http://`, or `zed://file/` URL, and
  `check_report.py` fails any other link. A web link opens in a new tab.
- **Tones.** The first cell of a row and each bar label set a colour when they are one of these
  words, before the first comma, in any case. Red means "act now": `blocker`, `critical`,
  `change requested`, `bug`, `fail`, `failed`, `broken`, `high`, `valid`, `not done`,
  `review miss`, and `worse`. Yellow means "act soon": `major`, `medium`, `partially valid`,
  `warn`, `warning`, `risk`, `skill gap`, and `mixed`. Blue means "context": `nit`, `minor`,
  `low`, `info`, `future`, `question`, `suggestion`, and `unknown`. Green means "done or no
  action": `pass`, `passed`, `ok`, `done`, `fixed`, `applied`, `resolved`, `replied`, `clear`,
  `invalid`, and `better`. Any other word, such as `no change`, gets no tone. So put the tier or
  the status in the first column.
- **Cards.** The page shows each row as a card in its section. The first column, each short
  one-line cell, and the `mono` cells form the kicker. `title` is the headline. With no `title`,
  the first long cell is the headline up to its first blank line. Each other long cell shows with
  its label, one under the other, with each fold that names it in `under`. The row visuals, the before and after, the folded cells, and the
  controls come next, in that order.
- **Row chip.** The chip above the headline shows the row ID. A click copies
  `/dev:sharpen @<path> <row ID>`, in each run and with no `skill` set. The page builds it, so add
  no field for it.
- **Row fold.** Set `fold` on a row to close it by default, such as a row that the user will most
  likely skip. `fold` is the text that shows while the row is closed, such as
  `"Skip: outside the ticket's scope"`. The kicker and the headline stay in view, and all the rest,
  controls included, goes in the fold. A click on the row in the timeline opens it.
- **Before and after.** A row can have a `before` visual and a `solutions` list. Each solution has
  a `title`, a one-sentence `how`, and an `after` visual of the same view as `before`. The first
  solution is marked Recommended. The script gives each solution a letter, `A` first.
- **Controls.** `controls` lists the lines that the user acts on, one under the other. Each has a
  `key`, a `label`, and a `kind`. A `choice` shows one radio for each of its `options`, or for each
  solution when it has none, and Skip. A `ticks` control shows one checkbox for each of its
  `options`, such as `["reply", "resolve"]`. Each line has its own note field, a text area that
  grows with its text. Set `note` for its placeholder, and `draft` to fill it with a draft, such as a reply that the user can edit. Set `skill` on a control to send its lines to another skill than the top `skill`.

**Done when:** the temp file holds the top fields and the new run.

## Step 3: Write the file

1. Run `python3 $SKILL_DIR/scripts/write_report.py <path> <json>`. To replace the latest run, put
   `--replace-latest` before `<path>`. `$SKILL_DIR` is this skill's base directory. `<path>` is the absolute path from Step 1. `<json>` is the temp file from
   Step 2. The script does these things:
   - It copies `template.html` with no change, except the `runs` block. On a re-run, it writes
     the whole file again from the current template.
   - It writes `</` as `<\/` in the JSON, so a `</script>` in the data does not close the block.
   - It writes `reports.js` in the same folder. The file lists each `.html` file there, this
     report included, newest first, in this form: `window.REPORTS = ["a.html", "b.html"];`. The
     page shows the other names as links in a fold at the top. A browser cannot list a local
     folder, so the page reads this file instead.
   - It prints the `file://` URL of the report.

   If the script exits 1, read its message, fix the temp file, and run it again. Put no HTML
   comment in a string.
2. Run `python3 $SKILL_DIR/scripts/check_report.py <path>`. It prints `ok` and exits 0, or prints
   one line for each error in the `runs` block, with a fix, and exits 1. On exit 1, fix the temp
   file, and run both scripts again.
3. Return the `file://` URL that the script printed, not a bare path. A caller shows this URL to
   the user, because an editor opens a bare path.

**Done when:** both scripts exit 0, and you return the `file://` URL.

To move a report to a new template with no new run, run
`python3 $SKILL_DIR/scripts/write_report.py --rebuild <path>`. The script writes the current
template around the `runs` block of the file, and keeps the block exactly as it is. It does not
write `reports.js`. Then run `check_report.py` on the file.

## The prompt

The page shows the latest run first: a hero with the answer and the overview visuals, then each section with its visuals and rows.
A section after the latest run holds the prompt that the controls build, with a copy button. Each earlier run comes after the prompt, in a closed fold.

The page is one column. It fits a 1440px screen, grows up to 2560px, and never scrolls sideways: long code and long paths wrap.
The report saves no pick, because the prompt is the output. The prompt has this form:

```text
/dev:resolve-feedback @/abs/path/to/walkthrough_pr-456.html
- r2.1 pick: A. Fail loudly. Show an error.
  Note: Keep the old name.
- r2.1 reply: reply+resolve
  Note: Fixed in 4f2c9e1.
    The old total no longer shows.
```

- Each control with a value gives one line: the row ID, the control `key`, and the value. A pick
  of a solution names its letter, title, and `how`. Ticks join with `+`. Skip gives no line.
- The note of that control goes on the next line, when it has text. Each later line of the note
  starts with four extra spaces, blank lines too. So a line that starts with `- ` is always a
  control line. To read the note, take each line up to the next line with less indent, and drop the
  four spaces.
- A control with its own `skill` puts its lines in a block for that skill. The blocks follow the order of the controls, with a blank line between them.

The skill that the prompt runs reads each named row, and the run that holds it, from the JSON
block.
