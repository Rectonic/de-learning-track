"""Raw zone writer with manifest.

Layout:
    raw/source=<>/dataset=<>/ingested_date=YYYY-MM-DD/run_id=<>/part-NNN.parquet
    + _MANIFEST.json (last write)
"""
from __future__ import annotations

import hashlib
import json
import os
import secrets
import tempfile
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


@dataclass
class FileEntry:
    path: str
    rows: int
    bytes: int
    sha256: str


@dataclass
class Manifest:
    run_id: str
    source: str
    dataset: str
    ingested_at: str
    logical_window: dict
    row_count: int
    byte_count: int
    files: list[FileEntry] = field(default_factory=list)
    schema_version: int = 1
    tool_version: str = "retail360@dev"
    status: str = "committed"


def _new_run_id() -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    return f"{ts}_{secrets.token_hex(3)}"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(64 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_parquet(table: pa.Table, dest: Path, compression: str = "snappy") -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(suffix=".parquet.tmp", dir=dest.parent)
    os.close(fd)
    try:
        pq.write_table(table, tmp, compression=compression)
        os.replace(tmp, dest)
    except Exception:
        Path(tmp).unlink(missing_ok=True)
        raise


def write_raw_run(
    *,
    root: Path,
    source: str,
    dataset: str,
    table: pa.Table,
    logical_window: dict,
    schema_version: int = 1,
    tool_version: str = "retail360@dev",
    rows_per_file: int = 100_000,
) -> Manifest:
    ingested_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    run_id = _new_run_id()
    run_dir = root / f"source={source}" / f"dataset={dataset}" / f"ingested_date={ingested_date}" / f"run_id={run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    files: list[FileEntry] = []
    n = table.num_rows
    for i, offset in enumerate(range(0, n, rows_per_file)):
        chunk = table.slice(offset, rows_per_file)
        part = run_dir / f"part-{i:03d}.parquet"
        _atomic_write_parquet(chunk, part)
        files.append(FileEntry(
            path=part.name,
            rows=chunk.num_rows,
            bytes=part.stat().st_size,
            sha256=_sha256(part),
        ))

    manifest = Manifest(
        run_id=run_id,
        source=source,
        dataset=dataset,
        ingested_at=datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        logical_window=logical_window,
        row_count=sum(f.rows for f in files),
        byte_count=sum(f.bytes for f in files),
        files=files,
        schema_version=schema_version,
        tool_version=tool_version,
        status="committed",
    )

    manifest_path = run_dir / "_MANIFEST.json"
    fd, tmp = tempfile.mkstemp(suffix=".json.tmp", dir=run_dir)
    os.close(fd)
    try:
        with open(tmp, "w") as f:
            json.dump(asdict(manifest), f, indent=2, default=str)
        os.replace(tmp, manifest_path)
    except Exception:
        Path(tmp).unlink(missing_ok=True)
        raise

    return manifest
