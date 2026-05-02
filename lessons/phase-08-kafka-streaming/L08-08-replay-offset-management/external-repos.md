# External repos — L08-08

1. **[apache/kafka](https://github.com/apache/kafka)** — `bin/kafka-consumer-groups.sh` source, supports все формы `--reset-offsets`.
2. **[Yelp/kafka-utils](https://github.com/Yelp/kafka-utils)** — production-grade CLI поверх Kafka admin API: `kafka-rewind`, `kafka-corruption-check`, multi-cluster.
3. **[linkedin/cruise-control](https://github.com/linkedin/cruise-control)** — broker-level rebalance, partition reassignment, offset metrics.
4. **[obsidiandynamics/kafdrop](https://github.com/obsidiandynamics/kafdrop)** — UI для просмотра consumer offsets и manual reset через web.
5. **[apache/spark](https://github.com/apache/spark)** — `KafkaSourceProvider` хранит offsets в `_spark_metadata` checkpoint; смотри `OffsetSeqLog`.
