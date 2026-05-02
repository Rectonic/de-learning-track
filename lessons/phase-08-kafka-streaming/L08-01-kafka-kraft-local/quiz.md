# Quiz — L08-01 Kafka KRaft

> Confidence до: __ / 6

> [!question] 1. Что такое KRaft и зачем он нужен?
> [!success]- Ответ
> Kafka Raft — режим, где brokers сами хранят metadata в `__cluster_metadata` topic через Raft consensus. Заменяет ZooKeeper. Меньше moving parts, быстрее старт, лучше масштабируется по partitions.

> [!question] 2. Broker / topic / partition / offset — определения?
> [!success]- Ответ
> Broker = процесс Kafka. Topic = логическая категория сообщений. Partition = физическое разбиение topic'а (parallelism unit). Offset = позиция consumer'а в partition.

> [!question] 3. Параллелизм consumer'ов внутри группы?
> [!success]- Ответ
> = min(partitions, consumers in group). Каждый partition назначается одному consumer в группе. Если consumer'ов больше чем partitions — лишние idle. Если меньше — кто-то берёт несколько.

> [!question] 4. Replication factor — что значит и default?
> [!success]- Ответ
> Сколько копий каждой partition держится на разных broker'ах для отказоустойчивости. Local dev = 1, prod = 3. RF=1 = single point of failure. min.insync.replicas обычно 2 при RF=3.

> [!question] 5. ZooKeeper deprecated — когда удалён?
> [!success]- Ответ
> Deprecated в Kafka 3.5, полностью удалён в 4.0. Все новые проекты должны быть на KRaft. Confluent предоставляет ZK-to-KRaft migration tool.

> [!question] 6. Зачем kafka-ui рядом с brokers?
> [!success]- Ответ
> Web UI для inspect topic'ов, partitions, messages, consumer groups, lag, schema registry. Альтернативы: Conduktor, Redpanda Console. CLI достаточно для базового, но UI ускоряет debugging.

> Confidence после: __ / 6
