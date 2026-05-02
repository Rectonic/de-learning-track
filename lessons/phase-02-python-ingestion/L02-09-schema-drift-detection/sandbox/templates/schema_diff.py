"""Schema diff: compare expected vs actual, classify severity."""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

Severity = Literal["INFO", "WARN", "BREAKING"]

WIDENINGS: dict[str, set[str]] = {
    "int32": {"int64", "float64"},
    "int64": {"float64"},
    "float32": {"float64"},
    "string": set(),
    "timestamp": set(),
}


@dataclass
class Field:
    name: str
    type: str
    required: bool


@dataclass
class Change:
    kind: str
    field: str
    severity: Severity
    detail: str = ""


class SchemaDriftError(Exception):
    def __init__(self, changes: list[Change]) -> None:
        self.changes = changes
        breaking = [c for c in changes if c.severity == "BREAKING"]
        super().__init__(f"{len(breaking)} BREAKING change(s): {[c.kind + ':' + c.field for c in breaking]}")


def load_schema(path: Path) -> list[Field]:
    raw = json.loads(path.read_text())
    return [Field(f["name"], f["type"], f["required"]) for f in raw["fields"]]


def derive_schema(rows: Iterable[dict[str, Any]]) -> list[Field]:
    """Простая эвристика для уроков. В прод — pyarrow.Schema или JSON Schema inference."""
    rows_list = list(rows)
    if not rows_list:
        return []
    seen: dict[str, Field] = {}
    nullable: dict[str, bool] = {}
    for row in rows_list:
        for k, v in row.items():
            t = _python_type(v)
            if k not in seen:
                seen[k] = Field(name=k, type=t, required=True)
                nullable[k] = v is None
            else:
                if v is None:
                    nullable[k] = True
                if t != "null" and seen[k].type == "null":
                    seen[k] = Field(k, t, seen[k].required)
    return [Field(f.name, f.type, required=not nullable.get(f.name, False)) for f in seen.values()]


def _python_type(v: object) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int64"
    if isinstance(v, float):
        return "float64"
    if isinstance(v, str):
        return "string"
    return "object"


def diff_schemas(expected: list[Field], actual: list[Field]) -> list[Change]:
    changes: list[Change] = []
    exp_by_name = {f.name: f for f in expected}
    act_by_name = {f.name: f for f in actual}

    for name, exp in exp_by_name.items():
        if name not in act_by_name:
            changes.append(Change("removed", name, "BREAKING", f"expected {exp.type}"))
            continue
        act = act_by_name[name]
        if exp.type != act.type:
            if act.type in WIDENINGS.get(exp.type, set()):
                changes.append(Change("type_widened", name, "INFO", f"{exp.type}→{act.type}"))
            else:
                changes.append(Change("type_changed", name, "BREAKING", f"{exp.type}→{act.type}"))
        if exp.required and not act.required:
            changes.append(Change("required_to_optional", name, "WARN", ""))
        if not exp.required and act.required:
            changes.append(Change("optional_to_required", name, "BREAKING", ""))

    for name, act in act_by_name.items():
        if name not in exp_by_name:
            sev: Severity = "INFO" if not act.required else "WARN"
            changes.append(Change("added", name, sev, f"new field {act.type} required={act.required}"))

    return changes


def assert_no_breaking(changes: list[Change]) -> None:
    if any(c.severity == "BREAKING" for c in changes):
        raise SchemaDriftError(changes)
