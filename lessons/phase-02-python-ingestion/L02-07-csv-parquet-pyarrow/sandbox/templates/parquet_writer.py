"""Atomic Parquet writer с явной schema."""

from __future__ import annotations

import logging
import os
import tempfile
from collections.abc import Iterable
from pathlib import Path
from typing import Any, Literal

import pyarrow as pa
import pyarrow.parquet as pq

logger = logging.getLogger(__name__)

Compression = Literal["snappy", "zstd", "gzip", "none"]


def write_parquet(
    rows: Iterable[dict[str, Any]],
    schema: pa.Schema,
    path: Path,
    *,
    compression: Compression = "snappy",
    row_group_size: int = 100_000,
) -> int:
    """Atomic write: rows → parquet с явной schema.

    Возвращает количество записанных строк.
    """
    rows_list = list(rows)
    if not rows_list:
        logger.warning("write_parquet: empty rows, no file created at %s", path)
        return 0

    table = pa.Table.from_pylist(rows_list, schema=schema)

    path.parent.mkdir(parents=True, exist_ok=True)

    fd, tmp_path = tempfile.mkstemp(suffix=".parquet.tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as out:
            pq.write_table(
                table,
                out,
                compression=compression,
                row_group_size=row_group_size,
                use_dictionary=True,
            )
        os.replace(tmp_path, path)
    except Exception:
        Path(tmp_path).unlink(missing_ok=True)
        raise

    logger.info("wrote %d rows → %s (compression=%s)", table.num_rows, path, compression)
    return table.num_rows


def read_parquet(path: Path) -> pa.Table:
    """Read как pyarrow Table. Для DataFrame — `.to_pandas()`."""
    return pq.read_table(path)


def read_parquet_columns(path: Path, columns: list[str]) -> pa.Table:
    """Читает только указанные колонки — column pruning."""
    return pq.read_table(path, columns=columns)
