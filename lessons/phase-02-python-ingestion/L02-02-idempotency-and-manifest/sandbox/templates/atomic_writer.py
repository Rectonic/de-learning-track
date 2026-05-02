"""Atomic write helpers — temp-file + rename pattern."""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path


def write_atomic_jsonl(rows: Iterable[dict[str, object]], dest: Path) -> int:
    """Write rows as JSONL atomically. Returns number of rows written."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    n = 0
    with tmp.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
    tmp.rename(dest)  # atomic on same filesystem
    return n


def write_atomic_bytes(data: bytes, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    tmp.write_bytes(data)
    tmp.rename(dest)
