---
name: install-agent-voice
description: Install the user's voice, the proof-read output style, to ~/.claude/output-styles/ and select it.
disable-model-invocation: true
---

# Install Agent Voice

Install the `proof-read` output style from this skill's `styles/` folder to
`~/.claude/output-styles/`, then select it in Claude Code's `outputStyle` setting. Each machine then
gets the same voice from one committed source. `/proof-read` also reads the installed copy.

## Step 1: Copy the style

```sh
mkdir -p ~/.claude/output-styles
cp "${CLAUDE_SKILL_DIR}/styles/Proof-Read.md" ~/.claude/output-styles/
rm -f ~/.claude/output-styles/{Terse,Orwells-Six,Simplified-Technical}.md
```

The `rm` removes the three styles that this skill no longer ships.

## Step 2: Select the style

Set `.outputStyle` in `~/.claude/settings.json` to `proof-read`, and keep each other setting:

```sh
settings=~/.claude/settings.json
[ -f "$settings" ] || echo '{}' > "$settings"
tmp=$(mktemp)
jq '.outputStyle = "proof-read"' "$settings" > "$tmp" && mv "$tmp" "$settings"
```

Claude Code finds a style by its frontmatter `name:`, not its file name.

## Step 3: Verify

```sh
diff "${CLAUDE_SKILL_DIR}/styles/Proof-Read.md" ~/.claude/output-styles/Proof-Read.md
jq -r '.outputStyle' ~/.claude/settings.json
```

The `diff` prints nothing, and `jq` prints `proof-read`. The voice starts in the next session.

## Uninstall

```sh
tmp=$(mktemp); jq 'del(.outputStyle)' ~/.claude/settings.json > "$tmp" && mv "$tmp" ~/.claude/settings.json
rm -f ~/.claude/output-styles/Proof-Read.md
```
