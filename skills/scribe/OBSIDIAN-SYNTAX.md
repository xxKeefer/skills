# Obsidian Syntax

The syntax that vault notes use, and the traps that an agent hits. Standard Markdown is assumed.
Adapted from the MIT-licensed `obsidianmd/obsidian-skills`.

## Links and Embeds

- Link a vault note with `[[Note]]`, `[[Note#Heading]]`, `[[Note#^block-id]]`, or `[[Note|Text]]`.
  Use `[text](url)` only for external URLs.
- A link resolves by file name, never by the `aliases` property. Write `[[Note|Alias]]`. A bare
  `[[Alias]]` stays unresolved.
- Inside a table, escape the alias pipe: `[[Note\|Alias]]`. Leave a blank line between a paragraph
  and the table that follows it.
- Embed with a leading `!`: `![[Note]]`, `![[Note#Heading]]`, `![[image.png|300]]`,
  `![[doc.pdf#page=3]]`.
- Define a block ID by ending a paragraph with ` ^block-id`. For a list or a quote, put the ID on
  its own line after the block.

## Callouts

```markdown
> [!note] Optional title
> Body.

> [!faq]- Collapsed by default
> A `+` after the type opens it by default.
```

Common types: `note`, `tip`, `warning`, `info`, `example`, `quote`, `bug`, `danger`, `success`,
`failure`, `question`, `abstract`, `todo`. Nest a callout with a second `>`.

## Properties and Tags

- Properties are YAML frontmatter at the top of the file.
- Quote a wikilink in a property: `up: "[[Note]]"`. An unquoted `[[Note]]` reads as a nested list.
- A tag holds letters, numbers, `_`, `-`, and `/`, with at least one non-number. A space ends it.
  `#1984` is not a tag. `#1984book` is.

## Comments

`%%hidden text%%` is hidden in reading view. A `%%` pair on their own lines hides the block
between them.
