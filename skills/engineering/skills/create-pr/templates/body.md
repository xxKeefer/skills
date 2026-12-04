# PR body

The body that `create-pr` writes. A reviewer already has the diff, the ticket, and CI. The body
says only what those three do not. The one-way door comes from Matt Pocock's
[`pr`](https://github.com/mattpocock/skills/blob/main/skills/engineering/pr/SKILL.md) skill.

## The shape

```markdown
<what changes and why, in one or two sentences>

<visual>

<ticket link>
```

Then add each line below only when it is true. Leave out the rest:

- `Merge after <PR or key>.` with a `merge` key or in a gh stack. `references/stack.md` gives the
  line.
- `**Hard to roll back:** <why>.` for a one-way door.
- A before and after screenshot, for a visual change, when the environment can take one.

## The sentence

- Say what changes, then why, in the words a teammate would use. Example: "We have Unleash feature
  flag support now, so this PR removes the old env vars and converts them to proper feature
  flags."
- Take the why from the plan's `goal`, else from the ticket. Write it so the reader does not open
  the ticket. With no goal and no ticket, write only what changes. Do not invent a reason.

## The visual

Run `/show-me` on the diff from `git diff --merge-base origin/<base> HEAD`. Take one text view or
one Mermaid view, and no HTML file. Show the shape of the change in a few lines, not each line of
the diff. Leave out a list that the diff repeats line for line.

## What the body never holds

- A heading, a collapsed block, or a second visual.
- A list of files, areas, tests, or commits. The diff shows them.
- A verification line or a test count. CI shows it.
- An AC table. The ticket holds the ACs, and the tests prove them.
- Agent words, such as gate, lane, slice, seam, surface, wave, persona, yardstick, done line, or
  blast radius.

## One-way doors

A two-way door is cheap to roll back: revert and redeploy. A one-way door is not. Each of these
makes a one-way door, even in a small diff:

- A schema or data migration, or a delete or rewrite of stored data.
- A message that leaves the system, such as an email, a notification, or a webhook.
- A change to a published contract, such as a public API, an event shape, or a released
  package.
- A change to a secret, a permission, or billing.

## The ticket link

Write the ticket key as a link: `[<KEY>](<url>)`. With no ticket, leave the line out.
