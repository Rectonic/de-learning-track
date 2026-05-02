"""Concatenate all lessons/**/anki.csv into a single anki/master.tsv ready for import.

Validates GUID uniqueness and column count.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "lessons"
OUT = ROOT / "anki" / "master.tsv"


def main() -> int:
    seen: dict[str, Path] = {}
    rows: list[str] = []
    for csv_path in sorted(LESSONS.glob("phase-*/L*/anki.csv")):
        for i, line in enumerate(csv_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip() or line.startswith("guid"):
                continue
            cols = line.split("\t")
            if len(cols) != 6:
                print(f"[ERROR] {csv_path}:{i} expected 6 tab-separated cols, got {len(cols)}")
                return 2
            guid = cols[0]
            if guid in seen:
                print(f"[ERROR] duplicate guid {guid} in {csv_path} and {seen[guid]}")
                return 2
            seen[guid] = csv_path
            rows.append(line)

    OUT.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} with {len(rows)} cards from {len({v for v in seen.values()})} lesson files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
