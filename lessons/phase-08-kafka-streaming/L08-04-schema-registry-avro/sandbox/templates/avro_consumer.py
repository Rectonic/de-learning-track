"""L08-04 — Avro consumer using Confluent Schema Registry."""

from __future__ import annotations

import signal
import sys

from confluent_kafka import Consumer, KafkaException
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroDeserializer
from confluent_kafka.serialization import (
    MessageField,
    SerializationContext,
    StringDeserializer,
)

TOPIC = "orders.events.avro"


def from_dict(obj: dict, ctx) -> dict:
    return obj


def main() -> None:
    sr = SchemaRegistryClient({"url": "http://localhost:8081"})
    avro_de = AvroDeserializer(sr, from_dict=from_dict)
    key_de = StringDeserializer("utf-8")

    c = Consumer(
        {
            "bootstrap.servers": "localhost:9092",
            "group.id": "avro-orders-consumer",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    c.subscribe([TOPIC])
    signal.signal(signal.SIGINT, lambda *_: (c.close(), sys.exit(0)))

    val_ctx = SerializationContext(TOPIC, MessageField.VALUE)
    key_ctx = SerializationContext(TOPIC, MessageField.KEY)

    while True:
        msg = c.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            raise KafkaException(msg.error())
        key = key_de(msg.key(), key_ctx)
        value = avro_de(msg.value(), val_ctx)
        print(f"key={key} value={value}")
        c.commit(msg, asynchronous=False)


if __name__ == "__main__":
    main()
