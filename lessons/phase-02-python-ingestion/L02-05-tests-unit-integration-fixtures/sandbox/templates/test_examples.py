"""Примеры pytest-практик: tmp_path, monkeypatch, parametrize, caplog."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest


def test_tmp_path_isolates(tmp_data_dir: Path) -> None:
    out = tmp_data_dir / "raw" / "orders.jsonl"
    out.write_text('{"id": 1}\n')
    assert out.exists()


def test_monkeypatch_env(mock_settings) -> None:
    import os

    assert os.environ["RETAIL360_API_KEY"] == "test-key-not-real"


@pytest.mark.parametrize(
    "value,expected",
    [
        ("0", 0),
        ("42", 42),
        ("-1", -1),
        ("999999", 999999),
    ],
)
def test_parametrize_int_parse(value: str, expected: int) -> None:
    assert int(value) == expected


@pytest.mark.parametrize(
    "bad",
    ["not-a-number", "", " ", "1.5", "1e10000"],
)
def test_parametrize_bad_input_raises(bad: str) -> None:
    with pytest.raises(ValueError):
        int(bad)


def test_caplog_captures_warnings(caplog: pytest.LogCaptureFixture) -> None:
    logger = logging.getLogger("test_module")
    with caplog.at_level(logging.WARNING):
        logger.warning("disk near full: %d%%", 92)
    assert "disk near full" in caplog.text
    assert "92" in caplog.text


@pytest.mark.slow
def test_marked_slow_excluded_by_default() -> None:
    """Этот тест не запустится без `pytest -m slow`."""
    import time

    time.sleep(0.01)
    assert True


@pytest.mark.integration
def test_marked_integration_excluded_by_default() -> None:
    """Запускается через `pytest -m integration` — например, с docker compose up."""
    assert True


def test_jsonl_round_trip(tmp_data_dir: Path) -> None:
    rows = [{"id": i, "name": f"customer-{i}"} for i in range(5)]
    out = tmp_data_dir / "raw" / "customers.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    read_back = [json.loads(line) for line in out.read_text().splitlines()]
    assert read_back == rows
