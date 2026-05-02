# External repos — L02-02

## Production-grade idempotency

1. **[apache/airflow — providers/standard/operators](https://github.com/apache/airflow/tree/main/airflow/providers/standard/operators)** — Airflow operators design предполагает idempotent re-execution. Читать docstrings и примеры.
2. **[dagster-io/dagster — software-defined assets](https://github.com/dagster-io/dagster)** — assets — это idempotent units of work. Их design philosophy в README отличный референс.

## Manifest patterns

3. **[delta-io/delta — `_delta_log/`](https://github.com/delta-io/delta)** — Delta Lake transaction log. Production-grade manifest за миллионы строк. Читай spec для понимания, как «хороший» manifest выглядит.
4. **[apache/iceberg — manifest specification](https://github.com/apache/iceberg/blob/main/format/spec.md)** — другой production manifest. Сравни с Delta — разные подходы к тем же проблемам.

## Atomic ops in cloud

5. **[aws-samples/amazon-s3-tar-tool](https://github.com/aws-samples/amazon-s3-tar-tool)** — пример как делать atomic upload в S3 (multipart + finalize).

## Дополнительное чтение

- [Airflow docs — Concepts: Idempotency](https://airflow.apache.org/docs/apache-airflow/stable/concepts/dag-run.html).
- [Designing Data-Intensive Applications, ch. 11](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/) — exactly-once delivery deconstructed.
