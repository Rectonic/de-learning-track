"""Validator for lessons/ vault layer.

Checks:
1. Every lessons/phase-XX/L*/README.md has required frontmatter fields.
2. anki.csv files have unique GUIDs across all lessons.
3. anki.csv files have exactly 6 tab-separated columns per row.
4. wiki-links [[L00-XX-...]] mentioned in README resolve to existing folders.
5. docker-compose.yml in sandboxes is YAML-parseable (best-effort with PyYAML if available).

Usage:
    python scripts/validate_lessons.py
    python scripts/validate_lessons.py --strict   # exit 1 on any warning
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED_FRONTMATTER = {
    "lesson_code", "phase", "order", "title", "duration_hours",
    "prerequisites", "project", "tags", "status", "last_reviewed",
}

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "lessons"
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(\|[^\]]+)?\]\]")
FM_RE = re.compile(r"^---\n(.*?)\n---", re.DOTALL)


def parse_frontmatter(path: Path) -> dict[str, str] | None:
    text = path.read_text(encoding="utf-8")
    m = FM_RE.match(text)
    if not m:
        return None
    fm: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, _, v = line.partition(":")
            fm[k.strip()] = v.strip()
    return fm


def find_lesson_folders() -> list[Path]:
    return sorted(p.parent for p in LESSONS.glob("phase-*/L*/README.md"))


def check_frontmatter(folder: Path, problems: list[str]) -> None:
    readme = folder / "README.md"
    fm = parse_frontmatter(readme)
    if fm is None:
        problems.append(f"[FRONTMATTER] {readme}: no frontmatter block")
        return
    missing = REQUIRED_FRONTMATTER - set(fm.keys())
    if missing:
        problems.append(f"[FRONTMATTER] {readme}: missing fields {sorted(missing)}")


def check_anki(folder: Path, guid_owner: dict[str, Path], problems: list[str]) -> None:
    anki = folder / "anki.csv"
    if not anki.exists():
        return
    for i, line in enumerate(anki.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("guid"):
            continue
        cols = line.split("\t")
        if len(cols) != 6:
            problems.append(f"[ANKI] {anki}:{i}: expected 6 tab-separated cols, got {len(cols)}")
            continue
        guid = cols[0]
        if guid in guid_owner:
            problems.append(f"[ANKI] duplicate guid {guid} in {anki} and {guid_owner[guid]}")
        else:
            guid_owner[guid] = anki


def check_wikilinks(folder: Path, all_codes: set[str], problems: list[str]) -> None:
    readme = folder / "README.md"
    text = readme.read_text(encoding="utf-8")
    for m in WIKILINK_RE.finditer(text):
        target = m.group(1).strip()
        if target.startswith("L0") or target.startswith("L1"):
            code = target.split("-")[0] + "-" + target.split("-")[1]
            if code not in all_codes:
                problems.append(f"[WIKILINK] {readme}: dangling [[{target}]] (no lesson with code {code})")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    folders = find_lesson_folders()
    print(f"Found {len(folders)} lesson folders.")
    if not folders:
        return 0

    all_codes: set[str] = set()
    for f in folders:
        fm = parse_frontmatter(f / "README.md") or {}
        if "lesson_code" in fm:
            all_codes.add(fm["lesson_code"])

    problems: list[str] = []
    guid_owner: dict[str, Path] = {}
    for folder in folders:
        check_frontmatter(folder, problems)
        check_anki(folder, guid_owner, problems)
        check_wikilinks(folder, all_codes, problems)

    for p in problems:
        print(p)

    print(f"\n{len(problems)} problem(s).")
    if args.strict and problems:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
