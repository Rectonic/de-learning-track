"""Retail 360 synthetic data generator.

Generates a consistent dataset across CSV, Parquet (Hive-partitioned), JSONL (events),
and a Postgres init.sql. Used by every sandbox in the lessons/ tree.

Determinism: seeded by `--seed`. Same seed + same `--rows-multiplier` => same data.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import click
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from faker import Faker

REGIONS = [
    "EMEA-North", "EMEA-South", "EMEA-East",
    "AMER-North", "AMER-South",
    "APAC-East", "APAC-South", "APAC-Oceania",
    "LATAM-North", "LATAM-South",
    "ME-Gulf", "AFRICA-West",
]
CHANNELS = ["paid_search", "social", "email", "affiliate", "organic", "direct"]
CATEGORIES = [
    "Electronics", "Apparel", "Home", "Beauty", "Sports",
    "Toys", "Grocery", "Books", "Auto", "Garden",
]


@dataclass
class Sizes:
    customers: int
    products: int
    stores: int
    orders: int
    items_per_order_avg: float
    events: int
    marketing_rows: int


def sizes_for(multiplier: float) -> Sizes:
    return Sizes(
        customers=int(50_000 * multiplier),
        products=int(5_000 * multiplier),
        stores=200,
        orders=int(1_000_000 * multiplier),
        items_per_order_avg=4.0,
        events=int(5_000_000 * multiplier),
        marketing_rows=int(50_000 * multiplier),
    )


def gen_customers(sz: Sizes, fake: Faker, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for cid in range(1, sz.customers + 1):
        region = rng.choice(REGIONS)
        rows.append({
            "customer_id": cid,
            "email": fake.unique.email(),
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "country": fake.country_code(),
            "region": region,
            "signup_date": fake.date_between(start_date="-3y", end_date="-1d"),
            "is_active": rng.random() > 0.05,
            "address": fake.street_address(),
            "version": 1,
        })
    return pd.DataFrame(rows)


def gen_products(sz: Sizes, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for pid in range(1, sz.products + 1):
        cat = rng.choice(CATEGORIES)
        rows.append({
            "product_id": pid,
            "sku": f"SKU-{pid:06d}",
            "name": f"{cat} item {pid}",
            "category": cat,
            "subcategory": f"{cat}-{int(rng.integers(1, 6))}",
            "unit_price_cents": int(rng.integers(199, 49999)),
            "is_active": rng.random() > 0.02,
        })
    return pd.DataFrame(rows)


def gen_stores(sz: Sizes, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for sid in range(1, sz.stores + 1):
        region = rng.choice(REGIONS)
        rows.append({
            "store_id": sid,
            "region": region,
            "country": region.split("-")[0],
            "opened_on": (datetime(2018, 1, 1) + timedelta(days=int(rng.integers(0, 1500)))).date(),
        })
    return pd.DataFrame(rows)


def gen_orders(
    sz: Sizes, customers: pd.DataFrame, stores: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    start = datetime(2024, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 4, 27, tzinfo=timezone.utc)
    span_seconds = int((end - start).total_seconds())

    customer_ids = customers["customer_id"].to_numpy()
    customer_regions = dict(zip(customer_ids, customers["region"].to_numpy()))
    store_ids = stores["store_id"].to_numpy()
    skewed_region = "EMEA-North"

    skew_mask = rng.random(sz.orders) < 0.35
    chosen_customers = np.where(
        skew_mask,
        rng.choice(customer_ids[customers["region"].to_numpy() == skewed_region], size=sz.orders, replace=True),
        rng.choice(customer_ids, size=sz.orders, replace=True),
    )

    seconds_offsets = rng.integers(0, span_seconds, size=sz.orders)
    created_at = [start + timedelta(seconds=int(s)) for s in seconds_offsets]

    rows = {
        "order_id": np.arange(1, sz.orders + 1),
        "customer_id": chosen_customers,
        "store_id": rng.choice(store_ids, size=sz.orders, replace=True),
        "region": [customer_regions[c] for c in chosen_customers],
        "channel": rng.choice(CHANNELS, size=sz.orders, replace=True),
        "created_at": created_at,
        "updated_at": created_at,
        "status": rng.choice(["placed", "paid", "shipped", "delivered", "refunded"], p=[0.05, 0.05, 0.15, 0.7, 0.05], size=sz.orders),
        "total_cents": rng.integers(500, 200_000, size=sz.orders),
    }
    df = pd.DataFrame(rows)

    # Anomalies
    null_mask_idx = rng.choice(df.index, size=int(0.001 * len(df)), replace=False)
    df.loc[null_mask_idx, "customer_id"] = pd.NA

    dup_idx = rng.choice(df.index, size=int(0.003 * len(df)), replace=False)
    dups = df.loc[dup_idx].copy()
    dups["created_at"] = dups["created_at"] + pd.Timedelta(seconds=1)
    df = pd.concat([df, dups], ignore_index=True)

    return df


def gen_order_items(sz: Sizes, orders: pd.DataFrame, products: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    items_per_order = np.maximum(1, rng.poisson(sz.items_per_order_avg, size=len(orders)))
    repeated_orders = np.repeat(orders["order_id"].to_numpy(), items_per_order)
    n = len(repeated_orders)
    return pd.DataFrame({
        "order_item_id": np.arange(1, n + 1),
        "order_id": repeated_orders,
        "product_id": rng.choice(products["product_id"].to_numpy(), size=n, replace=True),
        "quantity": rng.integers(1, 5, size=n),
        "unit_price_cents": rng.integers(199, 49999, size=n),
    })


def gen_events(sz: Sizes, customers: pd.DataFrame, rng: np.random.Generator) -> list[dict]:
    types = ["page_view", "add_to_cart", "checkout_start", "purchase", "search"]
    customer_ids = customers["customer_id"].to_numpy()
    now = datetime(2026, 4, 27, tzinfo=timezone.utc)
    events = []
    for _ in range(sz.events):
        cid = int(rng.choice(customer_ids))
        delay_days = int(rng.choice([0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 7, 14], p=[0.94/8, 0.94/8, 0.94/8, 0.94/8, 0.94/8, 0.94/8, 0.94/8, 0.94/8, 0.02, 0.02, 0.01, 0.01]))
        ts = now - timedelta(seconds=int(rng.integers(0, 60 * 60 * 24 * 30)))
        ingested_at = ts + timedelta(days=delay_days)
        events.append({
            "event_id": f"evt-{rng.integers(0, 1_000_000_000):010d}",
            "customer_id": cid,
            "event_type": str(rng.choice(types)),
            "event_time": ts.isoformat(),
            "ingested_at": ingested_at.isoformat(),
            "properties": {"path": f"/p/{rng.integers(1, 5000)}", "device": str(rng.choice(["desktop", "mobile", "tablet"]))},
        })
    return events


def write_csv_set(df_map: dict[str, pd.DataFrame], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, df in df_map.items():
        df.to_csv(out / f"{name}.csv", index=False)


def write_parquet_partitioned(df: pd.DataFrame, out: Path, partition_cols: list[str]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_to_dataset(table, root_path=str(out), partition_cols=partition_cols)


def write_postgres_init(df_map: dict[str, pd.DataFrame], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["-- Auto-generated DDL + sample COPY-from-CSV statements", ""]
    for name, df in df_map.items():
        cols = ", ".join(f'"{c}" TEXT' for c in df.columns)
        lines.append(f"DROP TABLE IF EXISTS {name} CASCADE;")
        lines.append(f"CREATE TABLE {name} ({cols});")
        lines.append(f"\\copy {name} FROM '/csv/{name}.csv' WITH (FORMAT csv, HEADER true);")
        lines.append("")
    out.write_text("\n".join(lines))


@click.command()
@click.option("--rows-multiplier", default=0.1, type=float, help="Scale all volumes (0.1 = 10x smaller, 1.0 = full).")
@click.option("--output", default="./out", type=click.Path(), help="Output directory.")
@click.option("--seed", default=42, type=int)
def main(rows_multiplier: float, output: str, seed: int) -> None:
    fake = Faker()
    Faker.seed(seed)
    random.seed(seed)
    rng = np.random.default_rng(seed)
    sz = sizes_for(rows_multiplier)
    out = Path(output)

    click.echo(f"Generating with multiplier={rows_multiplier} → orders={sz.orders:,}")
    customers = gen_customers(sz, fake, rng)
    products = gen_products(sz, rng)
    stores = gen_stores(sz, rng)
    orders = gen_orders(sz, customers, stores, rng)
    order_items = gen_order_items(sz, orders, products, rng)
    events = gen_events(sz, customers, rng)

    df_map = {
        "customers": customers,
        "products": products,
        "stores": stores,
        "orders": orders,
        "order_items": order_items,
    }

    write_csv_set(df_map, out / "csv")
    orders["order_date"] = pd.to_datetime(orders["created_at"]).dt.date.astype(str)
    write_parquet_partitioned(orders, out / "parquet" / "orders", partition_cols=["region", "order_date"])
    write_parquet_partitioned(order_items, out / "parquet" / "order_items", partition_cols=[])
    write_postgres_init(df_map, out / "seeds" / "postgres" / "init.sql")

    events_dir = out / "json"
    events_dir.mkdir(parents=True, exist_ok=True)
    with open(events_dir / "events.jsonl", "w") as f:
        for e in events:
            f.write(json.dumps(e) + "\n")

    click.echo(f"Done. Files in {out.resolve()}")


if __name__ == "__main__":
    main()
