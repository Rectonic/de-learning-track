"""Тесты — главный — повторный запуск НЕ перезаписывает данные и не дублирует."""

from __future__ import annotations

from pathlib import Path

import pytest

from manifest import load_manifest
from run_with_manifest import run_idempotent


def fake_rows():
    return [{"order_id": i, "amount_cents": 1000 + i} for i in range(50)]


def test_first_run_writes_manifest_and_data(tmp_path: Path) -> None:
    partition_dir = tmp_path / "raw" / "orders" / "load_date=2026-04-15"
    m = run_idempotent(
        table="orders",
        partition={"load_date": "2026-04-15"},
        partition_dir=partition_dir,
        output_filename="orders.jsonl",
        fetch_rows=fake_rows,
    )
    assert m.status == "success"
    assert m.rows_written == 50
    assert (partition_dir / "orders.jsonl").exists()


def test_second_run_skips_if_manifest_success(tmp_path: Path) -> None:
    partition_dir = tmp_path / "raw" / "orders" / "load_date=2026-04-15"
    args = dict(
        table="orders",
        partition={"load_date": "2026-04-15"},
        partition_dir=partition_dir,
        output_filename="orders.jsonl",
        fetch_rows=fake_rows,
    )
    m1 = run_idempotent(**args)
    first_started = m1.started_at
    m2 = run_idempotent(**args)
    assert m2.started_at == first_started, "should not re-run"
    assert m2.rows_written == 50

    # File still single, not duplicated.
    files = list(partition_dir.glob("*.jsonl"))
    assert len(files) == 1


def test_failed_run_can_be_retried(tmp_path: Path) -> None:
    partition_dir = tmp_path / "raw" / "orders" / "load_date=2026-04-15"
    call_count = {"n": 0}

    def flaky():
        call_count["n"] += 1
        if call_count["n"] == 1:
            raise RuntimeError("network blip")
        yield from fake_rows()

    args = dict(
        table="orders",
        partition={"load_date": "2026-04-15"},
        partition_dir=partition_dir,
        output_filename="orders.jsonl",
        fetch_rows=flaky,
    )
    with pytest.raises(RuntimeError):
        run_idempotent(**args)

    m_failed = load_manifest(partition_dir)
    assert m_failed is not None
    assert m_failed.status == "failed"

    # Retry — manifest with status=success now succeeds because manifest != success.
    # Но в нашем коде skip только при success — на failed мы перезапускаем.
    # Текущая реализация перезапустит. Это ожидаемое поведение.
    m2 = run_idempotent(**args)
    assert m2.status == "success"
    assert m2.rows_written == 50
