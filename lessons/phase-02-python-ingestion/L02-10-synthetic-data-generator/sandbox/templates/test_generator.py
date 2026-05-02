"""Reproducibility и referential integrity тесты."""

from __future__ import annotations

import random

from .generate_retail360 import (
    _seed_all,
    generate_customers,
    generate_orders,
    generate_products,
    generate_stores,
)


def test_seed_reproducibility() -> None:
    rng1, fake1 = _seed_all(42)
    a = generate_customers(20, rng1, fake1)
    rng2, fake2 = _seed_all(42)
    b = generate_customers(20, rng2, fake2)
    assert [r["customer_id"] for r in a] == [r["customer_id"] for r in b]
    assert [r["email"] for r in a] == [r["email"] for r in b]


def test_seed_difference() -> None:
    rng1, fake1 = _seed_all(1)
    rng2, fake2 = _seed_all(2)
    a = [r["customer_id"] for r in generate_customers(20, rng1, fake1)]
    b = [r["customer_id"] for r in generate_customers(20, rng2, fake2)]
    assert a != b


def test_referential_integrity_orders() -> None:
    rng, fake = _seed_all(42)
    customers = generate_customers(100, rng, fake)
    products = generate_products(50, rng, fake)
    stores = generate_stores(5, rng, fake)
    orders, items = generate_orders(200, customers, stores, products, rng)

    customer_ids = {c["customer_id"] for c in customers}
    store_ids = {s["store_id"] for s in stores}
    skus = {p["sku"] for p in products}

    assert all(o["customer_id"] in customer_ids for o in orders)
    assert all(o["store_id"] in store_ids for o in orders)
    assert all(it["sku"] in skus for it in items)


def test_status_distribution_within_tolerance() -> None:
    rng, fake = _seed_all(42)
    customers = generate_customers(100, rng, fake)
    products = generate_products(20, rng, fake)
    stores = generate_stores(5, rng, fake)
    orders, _ = generate_orders(2000, customers, stores, products, rng)
    paid = sum(1 for o in orders if o["status"] == "paid")
    assert 0.7 < paid / len(orders) < 0.9  # target 80%


def test_paid_at_only_for_paid() -> None:
    rng, fake = _seed_all(42)
    customers = generate_customers(50, rng, fake)
    products = generate_products(10, rng, fake)
    stores = generate_stores(3, rng, fake)
    orders, _ = generate_orders(200, customers, stores, products, rng)
    for o in orders:
        if o["status"] == "paid":
            assert o["paid_at"] is not None
        else:
            assert o["paid_at"] is None
