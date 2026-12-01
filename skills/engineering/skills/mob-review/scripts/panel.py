#!/usr/bin/env python3
"""Prints the panel for a diff, then its size in changed lines, with `over limit` above 400.

Usage: panel.py <files.txt> <diff.patch>
"""
import re
import sys

LIMIT = 400
NOT_COUNTED = re.compile(
    r"(^|/)(package-lock\.json|npm-shrinkwrap\.json|pnpm-lock\.yaml|go\.sum|[^/]*\.lock)$"
    r"|(^|/)(generated|__generated__|dist)/"
    r"|\.generated\.|\.min\.(js|css)$"
    r"|(^|/)__snapshots__/|\.snap$"
)
FILE_HEADER = re.compile(r"^diff --git a/.* b/(.*)$")


def changed_lines(patch):
    """Counts added and removed hunk lines, minus lockfiles, generated files, and snapshots."""
    total, path, in_hunk = 0, "", False
    for line in patch.splitlines():
        header = FILE_HEADER.match(line)
        if header:
            path, in_hunk = header.group(1), False
        elif line.startswith("@@"):
            in_hunk = True
        elif in_hunk and line[:1] in "+-" and line and not NOT_COUNTED.search(path):
            total += 1
    return total


def size_line(count):
    return f"size: {count} changed lines" + (", over limit" if count > LIMIT else "")


def main(files_path, patch_path):
    with open(patch_path) as f:
        print(size_line(changed_lines(f.read())))


if __name__ == "__main__":
    main(*sys.argv[1:3])
