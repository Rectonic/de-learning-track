"""Тесты валидации и quarantine."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from .exceptions_stub import BudgetExceeded
from .schemas import OrderRow
from .validate import check_threshold, validate_rows, write_validation_artifacts


def good_row() -> dict:
    return {
        "order_id": "o1",
        "customer_id": "c1",
        "store_id": "s1",
        "amount_cents": 4200,
        "currency": "USD",
        "status": "paid",
        "ordered_at": "2026-04-28T10:00:00",
        "paid_at": "2026-04-28T10:01:00",
    }


def test_all_good() -> None:
    rows = [good_row() for _ in range(5)]
    good, bad, report = validate_rows(rows, OrderRow)
    assert len(good) == 5
    assert len(bad) == 0
    assert report.bad_rate == 0.0


def test_mixed_quarantines_bad() -> None:
    rows = [
        good_row(),
        {**good_row(), "amount_cents": -100},  # ge=0 violated
        {**good_row(), "currency": "RUB"},  # not in literal
        {**good_row(), "ordered_at": "not-a-date"},  # type
        good_row(),
    ]
    good, bad, report = validate_rows(rows, OrderRow)
    assert len(good) == 2
    assert len(bad) == 3
    assert report.bad_count == 3
    assert report.total == 5
    assert 0 < report.bad_rate < 1


def test_quarantine_artifacts(tmp_path: Path) -> None:
    rows = [good_row(), {**good_row(), "currency": "RUB"}]
    _, bad, report = validate_rows(rows, OrderRow)
    write_validation_artifacts(bad, report, tmp_path)

    assert (tmp_path / "_validation.json").exists()
    assert (tmp_path / "bad_rows.jsonl").exists()

    parsed_report = json.loads((tmp_path / "_validation.json").read_text())
    assert parsed_report["total"] == 2
    assert parsed_report["bad_count"] == 1


def test_threshold_abort() -> None:
    rows = [good_row()] + [{**good_row(), "currency": "RUB"} for _ in range(4)]
    _, _, report = validate_rows(rows, OrderRow)
    with pytest.raises(BudgetExceeded):
        check_threshold(report, warn_rate=0.05, abort_rate=0.20)


def test_threshold_warn_does_not_raise(caplog: pytest.LogCaptureFixture) -> None:
    rows = [good_row() for _ in range(99)] + [{**good_row(), "currency": "RUB"}]
    _, _, report = validate_rows(rows, OrderRow)
    with caplog.at_level("WARNING"):
        check_threshold(report, warn_rate=0.005, abort_rate=0.5)
    assert any("bad_rate" in r.message for r in caplog.records)
