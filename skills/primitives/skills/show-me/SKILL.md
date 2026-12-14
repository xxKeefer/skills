---
name: show-me
description: >
  Show the current topic or a diff as the smallest visual that makes the point: pseudocode, a
  tree, Mermaid, a text diagram, a shaped diff, or one HTML file. Use when the user says "show
  me", "draw it", or "diagram this", or when another skill must show a change.
---

Show the target visually. Skip the preamble and keep prose brief. Pick the smallest view that
makes the key point clear. The target is the topic of the conversation, or the diff that the
calling skill names.

- Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- Show UI structure as a component tree, with the state and module boundaries that matter:

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- Show file responsibility or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

- Show component interaction, control flow, or data flow with Mermaid:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- Show a flow or a dependency graph in plain text, where Mermaid does not render, as a text
  diagram. Draw each box with box-drawing characters, and each arrow with a box-drawing line and
  one arrow head from `▲ ► ▼ ◄`. Use only ASCII, box-drawing characters, and these four arrow
  heads: no emoji, no `·`, no `×`, no `◆`. Draw one route on each line, and put a label on each
  route. Use `┌ ┐ └ ┘` for the corners of a box only. A route turns with `╭ ╮ ╰ ╯`, and joins
  a box or another route with `├ ┤ ┬ ┴`. Mermaid stays the view for an HTML file.

```text
┌───────┐  pass   ┌──────┐
│ build ├────────►│ ship │
└───┬───┘         └──────┘
    │ fail
    ▼
┌───────┐
│ fix   │
└───────┘
```

  Last, run the check on the diagram alone. `$SKILL_DIR` is this skill's base directory. Pipe the
  diagram to `python3 $SKILL_DIR/scripts/check_diagram.py -`, or give it a file path. Draw again
  until it prints `ok`.

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the
  diff shape to the topic.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

For a file-layout change:

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

For a call-tree change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

For a state or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- Show the whole block when most of it is new, when cut context would hide ownership or order, or
  when the user needs a target shape to copy:

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1)
  return `use the ${skillName} skill`
}
```

- For a visual UI, a layout, a state comparison, or a concept too dense for Mermaid, write one
  focused HTML file with `/write-to-file`: a diagram, an infographic, or a short slide deck,
  whichever fits the point. Show a product's own UI in the product's colours, type, and spacing.
  Style every other page with the brand in [`brand.md`](../write-report/brand.md). Use real
  labels and data. Support desktop and mobile. Then open it in the user's browser. A calling
  skill that writes to a text-only place, such as a PR body, takes no HTML file.

## Guidance

Place each visual next to the short text it supports. Keep only the calls, files, props, states,
and boundaries that answer the current question or settle the current point.

Use one view, or several. You will rarely use all of them. Do not overwhelm the user.
