#!/usr/bin/env python3
"""Prints the panel for a diff: one launch, judge, or skip line for each persona lane, from the
`guard-files`, `judge-hunks`, and `panel-model` keys of its frontmatter. Then prints the diff size
in changed lines, with `over limit` above 400. With `--repo`, each addendum in
`docs/agents/personas/` joins the launch or judge line of the lane that its `extends` key names.

Usage: panel.py <files.txt> <diff.patch> [--repo <path>]
"""
import argparse
import glob
import os
import re

LIMIT = 400
NOT_COUNTED = re.compile(
    r"(^|/)(package-lock\.json|npm-shrinkwrap\.json|pnpm-lock\.yaml|go\.sum|[^/]*\.lock)$"
    r"|(^|/)(generated|__generated__|dist)/"
    r"|\.generated\.|\.min\.(js|css)$"
    r"|(^|/)__snapshots__/|\.snap$"
)
FILE_HEADER = re.compile(r"^diff --git a/.* b/(.*)$")
SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def hunk_lines(patch):
    """Returns the added and removed lines of each file in the patch, without the + or -."""
    lines, path, in_hunk = {}, "", False
    for line in patch.splitlines():
        header = FILE_HEADER.match(line)
        if header:
            path, in_hunk = header.group(1), False
        elif line.startswith("@@"):
            in_hunk = True
        elif in_hunk and line[:1] in "+-" and line:
            lines.setdefault(path, []).append(line[1:])
    return lines


def changed_lines(patch):
    """Counts added and removed hunk lines, minus lockfiles, generated files, and snapshots."""
    return sum(len(v) for path, v in hunk_lines(patch).items() if not NOT_COUNTED.search(path))


def size_line(count):
    return f"size: {count} changed lines" + (", over limit" if count > LIMIT else "")


def unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def frontmatter(text):
    """Returns the flat keys and one-level lists of a SKILL.md frontmatter."""
    keys, key, lines = {}, None, text.split("\n")
    if lines[0] != "---":
        return keys
    for line in lines[1:]:
        if line == "---":
            break
        pair = re.match(r"([\w-]+):\s*(.*)$", line)
        item = re.match(r"\s*- (.*)$", line)
        if pair:
            key, value = pair.groups()
            keys[key] = unquote(value) if value else []
        elif item and isinstance(keys.get(key), list):
            keys[key].append(unquote(item.group(1)))
    return keys


def glob_regex(pattern):
    """Turns a glob into a regex: `**/` and `**` cross folders, `*` and `?` do not."""
    out = re.escape(pattern).replace(r"\*\*/", "\0").replace(r"\*\*", "\1")
    out = out.replace(r"\*", "[^/]*").replace(r"\?", "[^/]").replace("\0", "(.*/)?").replace("\1", ".*")
    return re.compile(out + "$")


def matches(path, pattern):
    """Tells if the glob matches the path, or the path after any of its folders."""
    parts = path.split("/")
    regex = glob_regex(pattern)
    return any(regex.match("/".join(parts[i:])) for i in range(len(parts)))


def in_guard(path, globs):
    includes = [g for g in globs if not g.startswith("!")]
    excludes = [g[1:] for g in globs if g.startswith("!")]
    return any(matches(path, g) for g in includes) and not any(matches(path, g) for g in excludes)


def lane_line(lane, keys, files, hunks):
    """Returns `launch`, `judge`, or `skip` for one lane, from its frontmatter keys."""
    role = keys.get("panel-model") or "mechanical reviewer"
    globs, patterns = keys.get("guard-files"), keys.get("judge-hunks") or []
    guarded = files if globs is None else [f for f in files if in_guard(f, globs)]
    if not guarded:
        return f"skip {lane} no file matches"
    if not patterns:
        return f"judge {lane} {role} no file guard" if globs is None else f"launch {lane} {role}"
    changed = [line for f in guarded for line in hunks.get(f, [])]
    for pattern in patterns:
        if any(re.search(pattern, line) for line in changed):
            return f"judge {lane} {role} {pattern}"
    return f"skip {lane} no changed line matches"


def addenda(repo):
    """Returns the addendum paths for each lane that an `extends` key names, in file name order."""
    found = {}
    for path in sorted(glob.glob(os.path.join(repo, "docs", "agents", "personas", "*.md"))):
        with open(path) as f:
            found.setdefault(frontmatter(f.read()).get("extends") or "", []).append(path)
    return found


def main(files_path, patch_path, repo=None):
    with open(files_path) as f:
        files = [line.strip() for line in f if line.strip()]
    with open(patch_path) as f:
        patch = f.read()
    hunks = hunk_lines(patch)
    extra = addenda(repo) if repo else {}
    for path in sorted(glob.glob(os.path.join(SKILLS, "persona-*", "SKILL.md")), key=os.path.dirname):
        lane = os.path.basename(os.path.dirname(path))[len("persona-"):]
        with open(path) as f:
            line = lane_line(lane, frontmatter(f.read()), files, hunks)
        if not line.startswith("skip "):
            line += "".join(f" addendum {a}" for a in extra.get(lane, []))
        extra.pop(lane, None)
        print(line)
    for path in extra.pop("", []):
        print(f"warn addendum {path} has no extends key")
    for lane, paths in extra.items():
        for path in paths:
            print(f"warn addendum {path} extends unknown lane {lane}")
    print(size_line(changed_lines(patch)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files")
    parser.add_argument("patch")
    parser.add_argument("--repo")
    a = parser.parse_args()
    main(a.files, a.patch, a.repo)
