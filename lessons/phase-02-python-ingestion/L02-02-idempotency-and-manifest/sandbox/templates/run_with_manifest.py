"""Idempotent runner — читает manifest, скипает успешные runs, регистрирует новые."""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from pathlib import Path

from atomic_writer import write_atomic_jsonl
from manifest import (
    Manifest,
    file_entry,
    load_manifest,
    make_run_id,
    now_utc,
    save_manifest,
)

logger = logging.getLogger(__name__)


def run_idempotent(
    *,
    table: str,
    partition: dict[str, str],
    partition_dir: Path,
    output_filename: str,
    fetch_rows: Callable[[], Iterable[dict[str, object]]],
    force: bool = False,
) -> Manifest:
    """Run an ingestion task idempotently.

    Если manifest есть и status='success' и не force — возвращаем сразу.
    """
    existing = load_manifest(partition_dir)
    if existing and existing.status == "success" and not force:
        logger.info(
            "skip: manifest %s already success (rows=%d)",
            existing.run_id, existing.rows_written,
        )
        return existing

    run_id = make_run_id(table, partition)
    manifest = Manifest(
        run_id=run_id,
        table=table,
        partition=partition,
        started_at=now_utc(),
        status="running",
    )
    save_manifest(manifest, partition_dir)

    output_path = partition_dir / output_filename
    try:
        n = write_atomic_jsonl(fetch_rows(), output_path)
        manifest.files = [file_entry(output_path)]
        manifest.rows_written = n
        manifest.completed_at = now_utc()
        manifest.status = "success"
        save_manifest(manifest, partition_dir)
        logger.info("done: %s wrote %d rows", run_id, n)
        return manifest
    except Exception as e:
        manifest.completed_at = now_utc()
        manifest.status = "failed"
        manifest.error = repr(e)
        save_manifest(manifest, partition_dir)
        logger.exception("failed: %s", run_id)
        raise
