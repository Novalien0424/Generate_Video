#!/usr/bin/env python3
"""Check the Claude skills in this folder against Anthropic's skill authoring guide.

    .venv-mv/bin/python skills/check_skills.py            # all skills, exit 1 on an error
    .venv-mv/bin/python skills/check_skills.py vortex-portal --warnings

Errors (the guide's hard rules): frontmatter name and description, a SKILL.md body over
500 lines, a local link that leads nowhere.
Warnings (the guide's advice): a reference file over 100 lines without a contents list near
its top, a reference that sends the reader on to another reference, a description that is
not in the third person.
Source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
"""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

ROOT = Path(__file__).resolve().parent
# Folders that hold Codex code or vendored packs, not Claude skills.
NOT_SKILLS = {"codex-harness", "vendor"}
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
# The guide's limits.
MAX_NAME, MAX_DESCRIPTION, MAX_BODY_LINES, CONTENTS_FROM_LINES = 64, 1024, 500, 100
# A contents list counts when it sits in the part a partial read would show.
CONTENTS_WITHIN_LINES = 15
LINK = re.compile(r"\]\(([^)\s]+)\)")
TABLE_REFERENCE = re.compile(r"^\|\s*`?(references/[\w./-]+\.md)`?\s*\|", re.M)
FIRST_OR_SECOND_PERSON = re.compile(r"^(I |I'|You |Your )|\b(I can|you can use)\b", re.I)


def local_targets(page: Path):
    """Yield (written target, resolved path) for every relative markdown link on a page."""
    text = re.sub(r"```.*?```", "", page.read_text(), flags=re.S)
    for target in LINK.findall(text):
        url = urlsplit(target)
        if url.scheme or not url.path:
            continue
        yield target, (page.parent / unquote(url.path)).resolve()


def check(skill: Path):
    """Return (errors, warnings, description length) for one skill folder."""
    errors, warnings = [], []
    page = skill / "SKILL.md"
    text = page.read_text()
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        return [f"{page}: no YAML frontmatter"], warnings, 0
    front, body = text[4:].split("\n---\n", 1)
    try:
        info = yaml.safe_load(front)
    except yaml.YAMLError as exc:
        return [f"{page}: frontmatter is not valid YAML ({str(exc).splitlines()[0]})"], warnings, 0
    if not isinstance(info, dict):
        return [f"{page}: frontmatter is not a mapping"], warnings, 0
    name, description = str(info.get("name", "")), str(info.get("description", "")).strip()

    if name != skill.name:
        errors.append(f"{page}: name {name!r} is not the folder name")
    if not NAME.fullmatch(name) or len(name) > MAX_NAME:
        errors.append(f"{page}: name must be lowercase letters, digits and hyphens, at most {MAX_NAME}")
    if re.search(r"anthropic|claude", name):
        errors.append(f"{page}: name uses a reserved word")
    if not description:
        errors.append(f"{page}: description is empty")
    if len(description) > MAX_DESCRIPTION:
        errors.append(f"{page}: description is {len(description)} characters (limit {MAX_DESCRIPTION})")
    if re.search(r"<[a-zA-Z/][^>]*>", description):
        errors.append(f"{page}: description contains an XML tag")
    if FIRST_OR_SECOND_PERSON.search(description):
        warnings.append(f"{page}: description is not in the third person")
    lines = body.count("\n") + 1
    if lines > MAX_BODY_LINES:
        errors.append(f"{page}: body is {lines} lines (limit {MAX_BODY_LINES})")

    pages = [page] + sorted(skill.glob("references/**/*.md"))
    for md in pages:
        for target, dest in local_targets(md):
            if not dest.exists():
                errors.append(f"{md.relative_to(ROOT)}: link {target} leads nowhere")
    # A "Read when" table can name its references as plain paths in the first column.
    for plain in sorted(set(TABLE_REFERENCE.findall(body))):
        if not (skill / plain).exists():
            errors.append(f"{page.relative_to(ROOT)}: names {plain}, which does not exist")
    linked_from_skill = {dest for _, dest in local_targets(page)}
    for md in pages[1:]:
        rel = md.relative_to(ROOT)
        head = "\n".join(md.read_text().splitlines()[:CONTENTS_WITHIN_LINES])
        if md.read_text().count("\n") > CONTENTS_FROM_LINES and not re.search(r"^#*\s*\**Contents", head, re.M | re.I):
            warnings.append(f"{rel}: over {CONTENTS_FROM_LINES} lines without a contents list in its first {CONTENTS_WITHIN_LINES}")
        if md.resolve() not in linked_from_skill and md.name not in body:
            warnings.append(f"{rel}: not named in SKILL.md, so it is reachable only through another reference")
    return errors, warnings, len(description)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skills", nargs="*", help="skill folder names (default: all)")
    parser.add_argument("--warnings", action="store_true", help="print warnings too")
    args = parser.parse_args()
    folders = sorted(p.parent for p in ROOT.glob("*/SKILL.md") if p.parent.name not in NOT_SKILLS)
    if args.skills:
        unknown = set(args.skills) - {f.name for f in folders}
        if unknown:
            sys.exit(f"no such skill: {', '.join(sorted(unknown))}; have {', '.join(f.name for f in folders)}")
        folders = [f for f in folders if f.name in args.skills]
    failed = 0
    for folder in folders:
        errors, warnings, size = check(folder)
        body = folder.joinpath("SKILL.md").read_text().count("\n")
        print(f"{folder.name}: description {size} chars, SKILL.md {body} lines, "
              f"{len(errors)} errors, {len(warnings)} warnings")
        for line in errors:
            print(f"  ERROR {line}")
        if args.warnings:
            for line in warnings:
                print(f"  warn  {line}")
        failed += len(errors)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
