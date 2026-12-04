# install-agent-voice

Installs the user's voice, the `proof-read` output style, and selects it in
`~/.claude/settings.json`. Each machine gets the same voice from one committed source.

- **Source:** `styles/Proof-Read.md` in this folder
- **Installs to:** `~/.claude/output-styles/Proof-Read.md`
- **Sets:** `.outputStyle` in `~/.claude/settings.json` to `proof-read`
- **Needs:** `jq`

Run **`/install-agent-voice`**, or run these commands from this folder:

```sh
mkdir -p ~/.claude/output-styles
cp styles/Proof-Read.md ~/.claude/output-styles/
settings=~/.claude/settings.json
[ -f "$settings" ] || echo '{}' > "$settings"
tmp=$(mktemp)
jq '.outputStyle = "proof-read"' "$settings" > "$tmp" && mv "$tmp" "$settings"
```

The voice starts in the next session.

## Uninstall

```sh
tmp=$(mktemp); jq 'del(.outputStyle)' ~/.claude/settings.json > "$tmp" && mv "$tmp" ~/.claude/settings.json
rm -f ~/.claude/output-styles/Proof-Read.md
```
