# Quiz — L08-02 Producer

> Confidence до: __ / 6

> [!question] 1. Как ключ выбирает partition?
> [!success]- Ответ
> `hash(key) % num_partitions`. Один и тот же key всегда идёт в одну partition. Без key — round-robin между partitions (или sticky partitioner с 2.4+).

> [!question] 2. Где ordering гарантирован?
> [!success]- Ответ
> Только в пределах одной partition. Между partitions нет глобального ordering — это design feature Kafka. Хочешь ordering per-entity → ключ = entity ID.

> [!question] 3. acks=all — что означает?
> [!success]- Ответ
> Producer ждёт подтверждения от всех in-sync replicas (ISR), не только leader. Максимальная durability. С min.insync.replicas=2 — выживет потеря 1 broker'а.

> [!question] 4. enable.idempotence=true — что даёт?
> [!success]- Ответ
> Producer добавляет sequence numbers + producer_id. Broker дедуплицирует retries → exactly-once в пределах session+partition. Default true с Kafka 3.0. Без неё retry создаёт дубли.

> [!question] 5. linger.ms vs throughput vs latency?
> [!success]- Ответ
> linger.ms = сколько producer ждёт чтобы собрать batch. 0 = минимальная latency. 5–50 ms = больше throughput через batching. Высокий volume = увеличить, low-latency финансы = 0.

> [!question] 6. Anti-pattern: ключ = order_id для ordering per-user?
> [!success]- Ответ
> Неправильно. order_id уникален → каждый order в свою partition → ordering per-user отсутствует. Ключ должен быть **группирующим** атрибутом (user_id для ordering per-user).

> Confidence после: __ / 6
