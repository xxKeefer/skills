# Scribe

Knowledge work over a corpus -- primarily the user's Obsidian vault, but the context-curation
skills (`define-*`) work against any corpus, including code repos. Vault-bound skills run from the
vault root. "Vault" = the Obsidian vault.

The domain covers three jobs:

- **Capture** utilitarian procedures -- terse, repeatable how-tos for chores the user wants to
  offload and forget (distinct from the longer articles in `*knowledge` and `*notes` fleeting thoughts).
- **Edit** existing notes -- one proof-reading pass against the user's voice that preserves
  Obsidian syntax.
- **Curate context** -- mine a corpus for its terminology and maintain a `CONTEXT.md` glossary
  (one file per context). Corpus-agnostic: code, vault, lore, or session logs.

## Vault Conventions

### Procedures Directory

Procedures live in the vault's knowledge directory, beside the longer articles.
`/add-procedure` finds it with `/discover-vault-directory *knowledge`.

A procedure file is a small collection of related procedures for one area (e.g. `git.md`,
`nix.md`), not necessarily one procedure per file. Entry format is defined per skill.

### Editing

The rules for every edit, starting with Obsidian syntax, live in [`HARD-RULES.md`](HARD-RULES.md).
`proof-read` links that file.

[`OBSIDIAN-SYNTAX.md`](OBSIDIAN-SYNTAX.md) holds the Obsidian syntax and its traps. `HARD-RULES.md`
and `CAPTURE.md` link it.

The voice itself lives in the `proof-read` output style that `utility:install-agent-voice` ships.
`proof-read` reads the installed copy. Change a voice rule in that style, not in the skill.

## Dependencies

Scribe skills reference `/grill` from the `primitives` plugin for HITL coaching mechanics, and
`/discover-vault-directory` to find vault folders. Both plugins must be installed.

## Skills

[`README.md`](README.md) holds the only skill table for this domain. Edit a skill row there.
