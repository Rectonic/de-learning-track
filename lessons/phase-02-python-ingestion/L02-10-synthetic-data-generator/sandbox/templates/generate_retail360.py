"""Generate Retail 360 synthetic dataset. Reproducible через --seed."""

from __future__ import annotations

import logging
import math
import random
import uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
import typer
from faker import Faker

logger = logging.getLogger(__name__)
app = typer.Typer()


COUNTRIES = [("US", 0.5), ("UK", 0.1), ("DE", 0.1), ("FR", 0.05), ("ES", 0.05), ("BR", 0.05), ("JP", 0.05), ("CA", 0.05), ("AU", 0.05)]
PRODUCT_CATEGORIES = ["electronics", "clothing", "books", "home", "sports", "beauty"]
STATUSES_WITH_WEIGHTS = [("paid", 80), ("pending", 12), ("cancelled", 5), ("refunded", 3)]


def _seed_all(seed: int) -> tuple[random.Random, Faker]:
    random.seed(seed)
    fake = Faker()
    Faker.seed(seed)
    return random.Random(seed), fake


def _det_uuid(rng: random.Random) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128)))


def _weighted(rng: random.Random, choices: list[tuple[str, float]]) -> str:
    total = sum(w for _, w in choices)
    r = rng.uniform(0, total)
    upto = 0.0
    for c, w in choices:
        if upto + w >= r:
            return c
        upto += w
    return choices[-1][0]


def _hour_peaked(rng: random.Random) -> int:
    """Gauss σ=3h, mean=19. Clipped to [0,23]."""
    h = int(rng.gauss(19, 3))
    return max(0, min(23, h))


def _date_factor(d: datetime) -> float:
    """Weekend traffic 70% of weekday."""
    return 0.7 if d.weekday() >= 5 else 1.0


def generate_customers(n: int, rng: random.Random, fake: Faker) -> list[dict[str, Any]]:
    rows = []
    for _ in range(n):
        c_id = _det_uuid(rng)
        rows.append(
            {
                "customer_id": c_id,
                "email": fake.email(),
                "full_name": fake.name(),
                "country": _weighted(rng, COUNTRIES),
                "created_at": fake.date_time_between(start_date="-3y", end_date="-1d", tzinfo=timezone.utc),
            }
        )
    return rows


def generate_products(n: int, rng: random.Random, fake: Faker) -> list[dict[str, Any]]:
    rows = []
    for i in range(n):
        rows.append(
            {
                "sku": f"SKU-{i:06d}",
                "name": fake.catch_phrase()[:80],
                "category": rng.choice(PRODUCT_CATEGORIES),
                "price_cents": rng.randint(199, 49999),
            }
        )
    return rows


def generate_stores(n: int, rng: random.Random, fake: Faker) -> list[dict[str, Any]]:
    return [
        {
            "store_id": f"ST-{i:03d}",
            "region": fake.city(),
            "country": _weighted(rng, COUNTRIES),
        }
        for i in range(n)
    ]


def generate_orders(
    n: int,
    customers: list[dict],
    stores: list[dict],
    products: list[dict],
    rng: random.Random,
    *,
    days: int = 365,
    end: datetime | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    end = end or datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    customer_ids = [c["customer_id"] for c in customers]
    store_ids = [s["store_id"] for s in stores]

    daily_weights = [_date_factor(end - timedelta(days=d)) for d in range(days)]
    total = sum(daily_weights)

    orders: list[dict] = []
    items: list[dict] = []

    for _ in range(n):
        r = rng.uniform(0, total)
        upto = 0.0
        day_offset = 0
        for d, w in enumerate(daily_weights):
            upto += w
            if upto >= r:
                day_offset = d
                break
        d = end - timedelta(days=day_offset)
        ordered_at = d.replace(hour=_hour_peaked(rng), minute=rng.randint(0, 59), second=rng.randint(0, 59))

        order_id = _det_uuid(rng)
        status = _weighted(rng, [(s, w) for s, w in STATUSES_WITH_WEIGHTS])
        basket_size = max(1, min(20, int(rng.lognormvariate(math.log(3), 0.6))))
        chosen_products = rng.sample(products, k=min(basket_size, len(products)))

        line_total = 0
        for p in chosen_products:
            qty = rng.randint(1, 3)
            price_drift = rng.uniform(0.95, 1.05)
            line_amount = int(p["price_cents"] * qty * price_drift)
            line_total += line_amount
            items.append(
                {
                    "order_id": order_id,
                    "sku": p["sku"],
                    "qty": qty,
                    "line_amount_cents": line_amount,
                }
            )

        paid_at = ordered_at + timedelta(minutes=rng.randint(1, 60)) if status == "paid" else None

        orders.append(
            {
                "order_id": order_id,
                "customer_id": rng.choice(customer_ids),
                "store_id": rng.choice(store_ids),
                "ordered_at": ordered_at,
                "paid_at": paid_at,
                "amount_cents": line_total,
                "currency": "USD",
                "status": status,
            }
        )

    return orders, items


def write_parquet(rows: list[dict], path: Path) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pylist(rows)
    pq.write_table(table, path, compression="snappy")
    logger.info("wrote %d rows → %s", len(rows), path)


def write_orders_partitioned(orders: list[dict], items: list[dict], out_dir: Path) -> None:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for o in orders:
        by_date[o["ordered_at"].strftime("%Y-%m-%d")].append(o)

    for date_str, day_rows in by_date.items():
        write_parquet(day_rows, out_dir / "orders" / f"order_date={date_str}" / "part-0000.parquet")

    write_parquet(items, out_dir / "order_items.parquet")


@app.command()
def main(
    seed: int = typer.Option(42, "--seed"),
    customers: int = typer.Option(50_000, "--customers"),
    products: int = typer.Option(5_000, "--products"),
    stores: int = typer.Option(50, "--stores"),
    orders: int = typer.Option(300_000, "--orders"),
    out: Path = typer.Option(Path("./data/seed"), "--out", file_okay=False),
) -> None:
    """Generate Retail 360 synthetic dataset."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s :: %(message)s")
    rng, fake = _seed_all(seed)

    logger.info("generating with seed=%d", seed)
    cust_rows = generate_customers(customers, rng, fake)
    prod_rows = generate_products(products, rng, fake)
    store_rows = generate_stores(stores, rng, fake)
    order_rows, item_rows = generate_orders(orders, cust_rows, store_rows, prod_rows, rng)

    write_parquet(cust_rows, out / "customers.parquet")
    write_parquet(prod_rows, out / "products.parquet")
    write_parquet(store_rows, out / "stores.parquet")
    write_orders_partitioned(order_rows, item_rows, out)

    logger.info("done: %d customers, %d products, %d orders, %d items", customers, products, orders, len(item_rows))


if __name__ == "__main__":
    app()
