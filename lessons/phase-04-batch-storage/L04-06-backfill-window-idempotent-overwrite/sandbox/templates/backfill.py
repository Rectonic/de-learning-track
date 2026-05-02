"""Backfill orders для window [from, to). Idempotent overwrite by date partition."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import typer

app = typer.Typer(no_args_is_help=True)


def gen_orders_for_dates(dates: list[date], rng: np.random.Generator) -> pa.Table:
    rows = []
    for d in dates:
        for i in range(rng.integers(800, 1200)):
            rows.append({
                "order_id": f"O{d.isoformat()}-{i:05d}",
                "customer_id": f"C{rng.integers(0, 10000):06d}",
                "order_date": d,
                "amount_cents": int(rng.integers(100, 100_000)),
            })
    return pa.Table.from_pylist(rows)


@app.command()
def run(
    since: datetime = typer.Option(..., "--from", formats=["%Y-%m-%d"]),
    until: datetime = typer.Option(..., "--to", formats=["%Y-%m-%d"]),
    out: Path = typer.Option(Path("./bronze/orders")),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    days = []
    d = since.date()
    while d < until.date():
        days.append(d)
        d += timedelta(days=1)

    if dry_run:
        typer.echo(f"DRY-RUN: would overwrite {len(days)} partitions in {out}")
        return

    rng = np.random.default_rng(42)
    table = gen_orders_for_dates(days, rng)
    pq.write_to_dataset(
        table,
        root_path=str(out),
        partition_cols=["order_date"],
        existing_data_behavior="delete_matching",
    )
    typer.echo(f"Backfilled {len(days)} partitions, rows={table.num_rows}")


if __name__ == "__main__":
    app()
