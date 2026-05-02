"""L08-03 — Kafka consumer with manual commit.

Run two instances in parallel и наблюдай rebalance.
"""

from __future__ import annotations

import json
import signal
import sys

from confluent_kafka import Consumer, KafkaException

TOPIC = "orders.events"
GROUP_ID = "retail360-orders-processor"


def make_consumer() -> Consumer:
    return Consumer(
        {
            "bootstrap.servers": "localhost:9092",
            "group.id": GROUP_ID,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "isolation.level": "read_committed",
        }
    )


def process(value: bytes) -> None:
    order = json.loads(value)
    print(f"  processed order={order['order_id']} user={order['user_id']} amount={order['amount']}")


def main() -> None:
    c = make_consumer()
    c.subscribe([TOPIC])
    print(f"subscribed to {TOPIC} as group={GROUP_ID}, ctrl+C to stop")

    def _stop(*_):
        print("\nclosing consumer...")
        c.close()
        sys.exit(0)

    signal.signal(signal.SIGINT, _stop)

    try:
        while True:
            msg = c.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                raise KafkaException(msg.error())
            print(f"[partition={msg.partition()} offset={msg.offset()}]")
            process(msg.value())
            c.commit(msg, asynchronous=False)
    finally:
        c.close()


if __name__ == "__main__":
    main()
