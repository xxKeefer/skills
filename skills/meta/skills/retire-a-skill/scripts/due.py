#!/usr/bin/env python3
"""List the deprecated skills that are due for deletion.

A skill is due when its `deprecated:` date is more than 30 days before today.
Output: one line per due skill, `<name>\t<deprecated date>\t<days>\t<count>`,
oldest first. The count is the number of calls that the skill owns in the skill usage store, which
this script first refreshes from the transcripts (0 when the store has none). A call to a live skill
of the same name does not count. A deprecated skill with no `deprecated:` key, or with a
value that is not a YYYY-MM-DD date, gives an error line on stderr and exit 1.

Usage: due.py [--root <repo>] [--store <file>] [--projects <dir>] [--today YYYY-MM-DD]
"""
import argparse
import collections
import datetime
import importlib.util
import os
import sys
from pathlib import Path

GRACE_DAYS = 30
DEFAULT_ROOT = Path(__file__).resolve().parents[5]

spec = importlib.util.spec_from_file_location("usage", Path(__file__).resolve().with_name("usage.py"))
usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usage)


def store_path():
    return os.environ.get("SKILL_USAGE_FILE", os.path.expanduser("~/.claude/skill-usage.jsonl"))


def count_calls(root, projects, store, today):
    skills, past = usage.repo_skills(root), usage.past_domains(root)
    events = usage.ingest(projects, store, today, usage.main_worktree(root))
    targets = (usage.owner(event["skill"], skills, past) for event in events)
    return collections.Counter(target[1] for target in targets if target)


def deprecated_date(skill_md):
    with open(skill_md) as f:
        lines = f.read().splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            return None
        key, _, value = line.partition(":")
        if key.strip() == "deprecated" and value.strip():
            return value.strip().strip("'\"")
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--store", default=store_path())
    parser.add_argument("--projects", default=os.path.expanduser("~/.claude/projects"))
    parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    args = parser.parse_args()

    calls = count_calls(args.root, args.projects, args.store, args.today)
    due = []
    failed = False
    for skill_md in sorted((args.root / "skills" / "deprecated" / "skills").glob("*/SKILL.md")):
        value = deprecated_date(skill_md)
        if value is None:
            print(
                f"error: {skill_md}: no deprecated: key. Fix: add deprecated: YYYY-MM-DD to the frontmatter.",
                file=sys.stderr,
            )
            failed = True
            continue
        try:
            date = datetime.date.fromisoformat(value)
        except ValueError:
            print(f"error: {skill_md}: bad deprecated: date '{value}'", file=sys.stderr)
            failed = True
            continue
        days = (args.today - date).days
        if days > GRACE_DAYS:
            name = skill_md.parent.name
            due.append((date, name, days, calls[f"deprecated:{name}"]))

    for date, name, days, count in sorted(due):
        print(f"{name}\t{date.isoformat()}\t{days}\t{count}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
