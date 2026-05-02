# Quiz — L08-03 Consumer & consumer groups

> Confidence до: __ / 5

> [!question] 1. Что такое consumer group?
> [!success]- Ответ
> Группа consumers, между которыми Kafka раздаёт partitions. Гарантия: каждое сообщение читает один consumer внутри группы. Max parallelism = num_partitions. Несколько групп читают одно сообщение независимо.

> [!question] 2. Manual commit ДО vs ПОСЛЕ process()?
> [!success]- Ответ
> ДО → at-most-once (можешь потерять при падении после commit но до process). ПОСЛЕ → at-least-once (можешь задвоить если упал между process и commit). At-least-once + idempotent processing = effectively exactly-once.

> [!question] 3. auto.offset.reset = earliest vs latest?
> [!success]- Ответ
> earliest = новая group читает с начала топика (replay/dev). latest = с текущего конца (live monitoring). Применяется ТОЛЬКО когда нет committed offset. Для существующей group игнорируется.

> [!question] 4. Что происходит при rebalancing?
> [!success]- Ответ
> Все consumers группы останавливаются (stop-the-world), group coordinator переназначает partitions, consumers возобновляют. С 3.0+ есть cooperative rebalancing — частичный rebalance без полной остановки (KIP-429).

> [!question] 5. Lag = ? Как читать?
> [!success]- Ответ
> high_watermark - current_committed_offset per partition. `kafka-consumer-groups.sh --describe --group <id>` или kafka-ui Consumer groups. Растущий lag без отката = consumer не успевает. Причины: slow process, partition skew, мало instances.

> Confidence после: __ / 5
