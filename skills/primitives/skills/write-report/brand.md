# HTML brand

Every skill that writes HTML uses this palette, these fonts, and these icons. The page follows the
reader's light or dark setting. There is no toggle.

The tokens are in [`brand.css`](brand.css). The `<head>` tags are in [`head.html`](head.html). Copy
both into a page as they are. `scripts/brand.spec.py` fails when a generator no longer matches.

## Colour

Use a token. Never use a raw hex value or another colour.

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `--canvas` | `#ffffff` | `#000000` | page background |
| `--surface-1` | `#f5f5f5` | `#121212` | panels, cards |
| `--surface-2` | `#ebebeb` | `#1e1e1e` | chips, inputs, inset blocks |
| `--fg` | `#121212` | `#f2f2f2` | text |
| `--muted` | `#5f5f5f` | `#a3a3a3` | secondary text, table heads |
| `--rule` | `#dfdfdf` | `#2a2a2a` | 1px borders and dividers |
| `--omen` | `#6641c1` | `#ff00ff` | accent: links, key numbers, primary |
| `--on-omen` | `#ffffff` | `#000000` | text on an `--omen` fill |
| `--success` | `#1a6b30` | `#4ade80` | done, saved |
| `--info` | `#0b5cad` | `#60a5fa` | neutral notice |
| `--warning` | `#8a5a00` | `#fbbf24` | take care |
| `--danger` | `#b3261e` | `#f87171` | error, delete |

- Status colours tint an icon and its text. Do not use one as a fill or a border.
- Never show a state with colour alone. Add an icon and words.
- Declare `<meta name="color-scheme" content="light dark">` and `color-scheme: light dark` on `:root`.

## Type and shape

- Headings use `--heading` (Noto Serif 700). Body text uses `--body` (Atkinson Hyperlegible Next).
  Labels, figures, and code use `--mono` (JetBrains Mono).
- A label is mono 700, uppercase, `letter-spacing: 0.08em`, and `--muted`. A section heading is a
  label in `--omen` with a 2px `--rule` above it.
- One radius: `--radius` (4px). No shadow, no blur, no gradient.
- Layers: canvas, then `--surface-1`, then `--surface-2`. A layer sits on the one below it.

## Icons

Load Phosphor from the CDN (the link is in `head.html`). Write `<i class="ph ph-warning"></i>` and put
the words next to it. Use one icon for each meaning.

| Icon class | Meaning | Colour |
| --- | --- | --- |
| `ph-chat-text` | notice with no status | none |
| `ph-check-square` | success, done, keep | `--success` |
| `ph-info` | information | `--info` |
| `ph-warning` | take care | `--warning` |
| `ph-warning-diamond` | error, failed | `--danger` |
| `ph-backspace` | delete | `--danger` |
| `ph-archive` | archive | `--warning` |
| `ph-copy` | copy | none |
| `ph-arrow-square-out` | opens another page | none |
| `ph-arrow-up`, `ph-arrow-down` | a value goes up, goes down | none |
| `ph-calendar-blank`, `ph-clock` | a date, a time | none |
| `ph-magnifying-glass` | search, filter | none |
| `ph-pencil-line` | edit | none |
