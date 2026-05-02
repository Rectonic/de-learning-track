# ADR-0013: Spark Structured Streaming как stream engine

## Status
Accepted — 2026-04-28

## Context

L11-01 матрица req #9 — engine для real-time fraud detection.
- **F4** Real-time fraud detection: events < 5 мин в DWH.
- **NFR2** Stream freshness < 5min в 99.9% (43 min downtime/мес budget).
- **C1** Команда 3 DE без dedicated streaming engineer.
- **C7** Spark expertise есть от batch (ADR-0012), Flink/Kafka Streams — нет.
- **ADR-0010** Iceberg target — нужен engine с Iceberg sink.
- **ADR-0012** EMR Serverless — нужен ту же compute platform.

## Decision

Используем **Spark Structured Streaming** на **EMR Serverless** для stream processing.
- Источник: Kafka (MSK) topic `orders.events`.
- Sink: Iceberg `silver.fact_orders_stream`.
- Checkpoint: S3 path `s3://retail360-streams/checkpoints/orders/`.
- Trigger: `Trigger.ProcessingTime("30 seconds")` (micro-batch, не continuous).
- Watermark: 10 minutes (compromise late events vs state size).

## Consequences

### Positive
- **Single engine для batch + stream**: переиспользуем Spark expertise (C7), один runtime, одна dependency tree.
- **Iceberg sink mature**: Iceberg streaming sink production-ready с 1.4+.
- **Same orchestration platform**: EMR Serverless для batch и stream — единая cost monitoring и IAM.
- **Backpressure built-in**: Structured Streaming управляет rate auto.
- **Exactly-once с Iceberg**: атомарные commits в Iceberg = no dups.
- **Kafka offsets managed automatically** (через checkpoint).

### Negative (acceptable)
- **Latency p99**: 30-60 секунд (micro-batch + commit), не sub-second. Для F4 (< 5 мин) — overkill comfortable, но не подходит для use cases requiring sub-second.
- **State size limits**: длинные windows + большое cardinality = memory pressure. Watermark 10min.
- **Operations complexity**: checkpoint corruption, schema evolution в state — known pitfalls (см. L08-08).
- **Не оптимально для CEP** (complex event processing patterns) — Flink был бы лучше для multi-stream joins с complex temporal logic.

### Neutral
- **Vendor-neutral**: Spark открыт, можно перенести.

## Alternatives considered

### Apache Flink (rejected, conditional revisit)
- Best-in-class streaming engine: true streaming (vs micro-batch), exactly-once semantics, complex event processing, lower latency.
- **Rejected because:** C7 — команда не знает. Learning curve 2-3 месяца до production. F4 latency 5 минут = Spark достаточно. AWS Managed Service for Apache Flink = добавляет ещё один компонент к мониторингу. Если бы NFR2 < 1s — Flink был бы оправдан.

### Kafka Streams (rejected)
- Лёгкий, deploy как Java app, нет cluster.
- **Rejected because:** Java/Scala команда не знает (C7), также Kafka Streams sink в Iceberg — не native (нужен custom). Output sink limited.

### AWS Lambda + Kinesis (rejected)
- Truly serverless, pay-per-event.
- **Rejected because:** Lambda timeout 15 мин — не подходит для stateful streaming. Kinesis vs Kafka — у нас есть MSK (existing), нет смысла дублировать. State management в Lambda — DynamoDB + complexity.

### Materialize / Rising Wave (rejected)
- Streaming SQL, low-latency, постоянно maintained materialized views.
- **Rejected because:** доп. compute platform для одного use case = NFR3 violation. Vendor early-stage. Learning curve.

## Trigger to revisit

- **Latency**: requirement сжимается до < 30s end-to-end → revisit Flink.
- **Pattern complexity**: появление multi-stream joins с temporal logic > 3 → Flink CEP.
- **Cost**: EMR Serverless streaming cost > $400/мес → возможно Flink standalone дешевле.
- **Scale**: > 100k events/sec sustained → revisit (Spark может стать bottleneck без cluster tuning).

## Verification

| Metric | Target | Source | Frequency |
|---|---|---|---|
| End-to-end latency p99 | < 5 min | OpenLineage + custom timestamp diff | per minute |
| Streaming uptime SLO | 99.9% | EMR app status + custom heartbeat | monthly |
| DLQ rate | < 0.1% | DLQ topic count / total events | daily |
| Checkpoint size growth | < 100MB/day baseline | S3 checkpoint dir size | daily |
| Late events (post-watermark drops) | < 0.5% of events | Spark accumulator metrics | daily |

## References
- ADR-0010 (Iceberg sink).
- ADR-0012 (EMR Serverless platform).
- L08-05 (Spark Streaming basics), L08-06 (watermark), L08-07 (DLQ).
- L11-01 architecture-matrix #9.
- F4, NFR2, C7 in `requirements.md`.
