"""L08-02 — Kafka producer with keyed messages.

Prereq: L08-01 sandbox running (Kafka на localhost:9092, topic orders.events).

Run:
    pip install confluent-kafka
    python templates/producer.py
"""

from __future__ import annotations

import json
import random
import time

from confluent_kafka import Producer

TOPIC = "orders.events"
USERS = [f"u{i:03d}" for i in range(20)]
COUNTRIES = ["US", "DE", "FR"]


def make_producer() -> Producer:
    return Producer(
        {
            "bootstrap.servers": "localhost:9092",
            "client.id": "retail360-orders-producer",
            "acks": "all",
            "enable.idempotence": True,
            "linger.ms": 20,
            "compression.type": "zstd",
            "delivery.timeout.ms": 60_000,
        }
    )


def delivery_report(err, msg) -> None:
    if err:
        print(f"ERROR: {err}")
    else:
        print(
            f"OK key={msg.key().decode()} topic={msg.topic()} "
            f"partition={msg.partition()} offset={msg.offset()}"
        )


def main() -> None:
    p = make_producer()
    for i in range(1000):
        user = random.choice(USERS)
        order = {
            "order_id": f"o{i:06d}",
            "user_id": user,
            "country": random.choice(COUNTRIES),
            "amount": round(random.uniform(5, 500), 2),
            "ts": time.time(),
        }
        p.produce(
            topic=TOPIC,
            key=user.encode("utf-8"),
            value=json.dumps(order).encode("utf-8"),
            on_delivery=delivery_report,
        )
        p.poll(0)
    p.flush()
    print("\ndone, all 1000 messages flushed")


if __name__ == "__main__":
    main()
