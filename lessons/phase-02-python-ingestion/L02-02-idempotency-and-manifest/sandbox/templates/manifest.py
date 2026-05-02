"""Manifest — отдельный файл per run, описывающий что было сделано.

Хранится рядом с данными как `_manifest.json` в той же partition-директории.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

Status = Literal["running", "success", "failed"]


@dataclass
class FileEntry:
    path: str
    size_bytes: int
    sha256: str


@dataclass
class Manifest:
    run_id: str
    table: str
    partition: dict[str, str]
    started_at: str
    completed_at: str | None = None
    status: Status = "running"
    rows_written: int = 0
    files: list[FileEntry] = field(default_factory=list)
    source_state: dict[str, object] = field(default_factory=dict)
    error: str | None = None


def manifest_path(partition_dir: Path) -> Path:
    return partition_dir / "_manifest.json"


def load_manifest(partition_dir: Path) -> Manifest | None:
    path = manifest_path(partition_dir)
    if not path.exists():
        return None
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["files"] = [FileEntry(**f) for f in raw.get("files", [])]
    return Manifest(**raw)


def save_manifest(manifest: Manifest, partition_dir: Path) -> None:
    """Atomic write — manifest должен либо целиком обновиться, либо остаться старым."""
    path = manifest_path(partition_dir)
    tmp = path.with_suffix(".json.tmp")
    partition_dir.mkdir(parents=True, exist_ok=True)
    tmp.write_text(
        json.dumps(asdict(manifest), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    tmp.rename(path)


def file_entry(path: Path) -> FileEntry:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return FileEntry(
        path=str(path),
        size_bytes=path.stat().st_size,
        sha256=h.hexdigest(),
    )


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_run_id(table: str, partition: dict[str, str]) -> str:
    parts = "_".join(f"{k}={v}" for k, v in sorted(partition.items()))
    return f"ingest-{table}-{parts}"
