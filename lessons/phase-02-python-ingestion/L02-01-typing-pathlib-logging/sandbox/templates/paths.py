"""Path helpers для medallion-структуры data lake."""

from __future__ import annotations

from datetime import date
from pathlib import Path


def raw_path(data_root: Path, table: str, dt: date) -> Path:
    """Hive-style partitioning: <data_root>/raw/<table>/load_date=YYYY-MM-DD/."""
    return data_root / "raw" / table / f"load_date={dt.isoformat()}"


def bronze_path(data_root: Path, table: str) -> Path:
    return data_root / "bronze" / table


def silver_path(data_root: Path, table: str) -> Path:
    return data_root / "silver" / table


def gold_path(data_root: Path, table: str) -> Path:
    return data_root / "gold" / table


def ensure_dir(path: Path) -> Path:
    """mkdir -p эквивалент. Возвращает путь, чтобы можно было использовать chained."""
    path.mkdir(parents=True, exist_ok=True)
    return path
