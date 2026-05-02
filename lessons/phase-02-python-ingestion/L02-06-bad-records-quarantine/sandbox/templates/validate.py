"""Validate rows against pydantic model. Возвращает (good, bad)."""

from __future__ import annotations

import json
import logging
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)


@dataclass
class ValidationReport:
    total: int = 0
    good_count: int = 0
    bad_count: int = 0
    reasons: Counter[str] = field(default_factory=Counter)

    @property
    def bad_rate(self) -> float:
        return self.bad_count / self.total if self.total else 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "total": self.total,
            "good_count": self.good_count,
            "bad_count": self.bad_count,
            "bad_rate": round(self.bad_rate, 4),
            "reasons": dict(self.reasons.most_common()),
        }


def validate_rows(
    rows: Iterable[dict[str, Any]],
    schema: type[BaseModel],
) -> tuple[list[BaseModel], list[dict[str, Any]], ValidationReport]:
    """Validate каждую row. Bad — в отдельный список с reason. Не raise."""
    good: list[BaseModel] = []
    bad: list[dict[str, Any]] = []
    report = ValidationReport()

    for row in rows:
        report.total += 1
        try:
            model = schema.model_validate(row)
            good.append(model)
            report.good_count += 1
        except ValidationError as e:
            errors = e.errors()
            reason_keys = {f"{'.'.join(str(p) for p in err['loc'])}: {err['type']}" for err in errors}
            for k in reason_keys:
                report.reasons[k] += 1
            bad.append({"_row": row, "_errors": errors})
            report.bad_count += 1

    return good, bad, report


def write_validation_artifacts(
    bad: list[dict[str, Any]],
    report: ValidationReport,
    dst_dir: Path,
) -> None:
    """Пишет bad rows в JSONL и validation report в JSON."""
    dst_dir.mkdir(parents=True, exist_ok=True)

    if bad:
        bad_path = dst_dir / "bad_rows.jsonl"
        with bad_path.open("w", encoding="utf-8") as f:
            for entry in bad:
                f.write(json.dumps(entry, default=str) + "\n")

    report_path = dst_dir / "_validation.json"
    report_path.write_text(json.dumps(report.to_dict(), indent=2))
    logger.info("validation report: %s", report.to_dict())


def check_threshold(
    report: ValidationReport,
    *,
    warn_rate: float = 0.05,
    abort_rate: float = 0.20,
) -> None:
    """Threshold pattern. Raise если abort_rate exceeded."""
    from .exceptions_stub import BudgetExceeded

    if report.bad_rate >= abort_rate:
        msg = f"bad_rate={report.bad_rate:.2%} >= abort_rate={abort_rate:.2%}, source likely broken"
        logger.error(msg)
        raise BudgetExceeded(msg)
    if report.bad_rate >= warn_rate:
        logger.warning("bad_rate=%.2f%% >= warn_rate=%.2f%%", report.bad_rate * 100, warn_rate * 100)
