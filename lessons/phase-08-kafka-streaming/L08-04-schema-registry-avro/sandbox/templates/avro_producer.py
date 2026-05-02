"""L08-04 — Avro producer using Confluent Schema Registry."""

from __future__ import annotations

import random
import time
from pathlib import Path

from confluent_kafka import Producer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer
from confluent_kafka.serialization import (
    MessageField,
    SerializationContext,
    StringSerializer,
)

TOPIC = "orders.events.avro"
SCHEMA_PATH = Path(__file__).with_name("event.avsc")


def to_dict(obj: dict, ctx) -> dict:
    return obj


def main() -> None:
    sr = SchemaRegistryClient({"url": "http://localhost:8081"})
    schema_str = SCHEMA_PATH.read_text()
    avro_ser = AvroSerializer(sr, schema_str, to_dict)
    key_ser = StringSerializer("utf-8")

    p = Producer(
        {
            "bootstrap.servers": "localhost:9092",
            "client.id": "avro-orders-producer",
            "acks": "all",
            "enable.idempotence": True,
        }
    )

    ctx = SerializationContext(TOPIC, MessageField.VALUE)
    key_ctx = SerializationContext(TOPIC, MessageField.KEY)

    for i in range(50):
        user = f"u{i % 5:03d}"
        order = {
            "order_id": f"o{i:06d}",
            "user_id": user,
            "country": random.choice(["US", "DE", "FR"]),
            "amount": round(random.uniform(5, 500), 2),
            "ts": int(time.time() * 1000),
        }
        p.produce(
            topic=TOPIC,
            key=key_ser(user, key_ctx),
            value=avro_ser(order, ctx),
        )
        p.poll(0)
    p.flush()
    print(f"sent 50 Avro messages to {TOPIC}")


if __name__ == "__main__":
    main()
