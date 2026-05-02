"""Пример pipeline'а с правильным baseline'ом — типы, pathlib, logger."""

from __future__ import annotations

import logging
from collections.abc import Iterable
from datetime import date
from pathlib import Path

from config import Settings
from logging_setup import setup_logging
from paths import ensure_dir, raw_path

logger = logging.getLogger(__name__)


def fake_fetch_orders(since: date, limit: int = 100) -> Iterable[dict[str, object]]:
    """Заглушка под реальный API client (см. L02-03)."""
    for i in range(limit):
        yield {
            "order_id": 1000 + i,
            "customer_id": 42 + (i % 10),
            "order_ts": f"{since.isoformat()}T10:00:00Z",
            "amount_cents": 1000 + i * 13,
            "status": "completed",
        }


def write_jsonl(rows: Iterable[dict[str, object]], dest: Path) -> int:
    """Записать rows в jsonl, вернуть число записанных строк."""
    import json
    ensure_dir(dest.parent)
    n = 0
    with dest.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
    return n


def run_ingest(settings: Settings, run_date: date) -> None:
    logger.info("ingest started for %s", run_date.isoformat())
    target_dir = raw_path(settings.data_root, "orders", run_date)
    target_file = target_dir / "orders.jsonl"
    rows = fake_fetch_orders(since=run_date)
    n = write_jsonl(rows, target_file)
    logger.info("ingest completed: wrote %d rows to %s", n, target_file)


def main() -> None:
    settings = Settings.from_env()
    setup_logging(settings.log_level)
    run_ingest(settings, date.today())


if __name__ == "__main__":
    main()
