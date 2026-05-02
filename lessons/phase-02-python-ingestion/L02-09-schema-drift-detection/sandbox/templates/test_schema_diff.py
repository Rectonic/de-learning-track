"""Drift detection: каждая категория — отдельный тест."""

from __future__ import annotations

import pytest

from .schema_diff import (
    Change,
    Field,
    SchemaDriftError,
    assert_no_breaking,
    diff_schemas,
)


def expected() -> list[Field]:
    return [
        Field("order_id", "string", True),
        Field("amount_cents", "int64", True),
        Field("paid_at", "timestamp", False),
    ]


def test_no_drift() -> None:
    actual = expected()
    assert diff_schemas(expected(), actual) == []


def test_added_optional_is_info() -> None:
    actual = expected() + [Field("shipping_method", "string", required=False)]
    diff = diff_schemas(expected(), actual)
    assert len(diff) == 1
    assert diff[0].kind == "added"
    assert diff[0].severity == "INFO"


def test_added_required_is_warn() -> None:
    actual = expected() + [Field("region", "string", required=True)]
    diff = diff_schemas(expected(), actual)
    assert any(c.kind == "added" and c.severity == "WARN" for c in diff)


def test_removed_is_breaking() -> None:
    actual = [f for f in expected() if f.name != "amount_cents"]
    diff = diff_schemas(expected(), actual)
    assert any(c.kind == "removed" and c.severity == "BREAKING" for c in diff)
    with pytest.raises(SchemaDriftError):
        assert_no_breaking(diff)


def test_type_widened_is_info() -> None:
    actual = [
        Field("order_id", "string", True),
        Field("amount_cents", "float64", True),  # widened from int64
        Field("paid_at", "timestamp", False),
    ]
    diff = diff_schemas(expected(), actual)
    assert any(c.kind == "type_widened" and c.severity == "INFO" for c in diff)


def test_type_changed_is_breaking() -> None:
    actual = [
        Field("order_id", "int64", True),  # was string
        Field("amount_cents", "int64", True),
        Field("paid_at", "timestamp", False),
    ]
    diff = diff_schemas(expected(), actual)
    assert any(c.kind == "type_changed" and c.severity == "BREAKING" for c in diff)


def test_optional_to_required_is_breaking() -> None:
    actual = [
        Field("order_id", "string", True),
        Field("amount_cents", "int64", True),
        Field("paid_at", "timestamp", required=True),  # was optional
    ]
    diff = diff_schemas(expected(), actual)
    assert any(c.kind == "optional_to_required" and c.severity == "BREAKING" for c in diff)


def test_required_to_optional_is_warn() -> None:
    actual = [
        Field("order_id", "string", required=False),  # was required
        Field("amount_cents", "int64", True),
        Field("paid_at", "timestamp", False),
    ]
    diff = diff_schemas(expected(), actual)
    assert any(c.kind == "required_to_optional" and c.severity == "WARN" for c in diff)
