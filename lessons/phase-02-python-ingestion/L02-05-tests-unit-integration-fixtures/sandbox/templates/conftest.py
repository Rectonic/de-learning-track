"""Общие фикстуры. pytest автоматически подхватывает conftest.py."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest


@pytest.fixture
def tmp_data_dir(tmp_path: Path) -> Path:
    """Создаёт data_root с подпапками raw/bronze/silver/gold."""
    for layer in ("raw", "bronze", "silver", "gold"):
        (tmp_path / layer).mkdir()
    return tmp_path


@pytest.fixture
def mock_settings(monkeypatch: pytest.MonkeyPatch, tmp_data_dir: Path):
    """Подменяет env переменные для тестов. Откатывается автоматически."""
    monkeypatch.setenv("RETAIL360_API_KEY", "test-key-not-real")
    monkeypatch.setenv("RETAIL360_DATA_ROOT", str(tmp_data_dir))
    monkeypatch.setenv("RETAIL360_LOG_LEVEL", "DEBUG")
    yield


@pytest.fixture(autouse=True)
def reset_logging():
    """Сбрасывает logging config между тестами — иначе captured logs накапливаются."""
    yield
    logging.getLogger().handlers.clear()
