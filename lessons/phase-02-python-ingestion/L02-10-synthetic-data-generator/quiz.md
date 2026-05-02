# Quiz — L02-10 Synthetic data generator

> Confidence до: __ / 5

> [!question] 1. Зачем seed?
> [!success]- Ответ
> Reproducibility. Тот же seed → тот же dataset. Без seed — каждый прогон генерирует разные данные → flaky tests, нет sha-эквивалентности артефактов между разработчиками.

> [!question] 2. Почему 3 разных seed-а (random, numpy, Faker)?
> [!success]- Ответ
> Faker.seed() не покрывает numpy/random. Если используешь несколько RNG — фиксируй каждый. Иначе один источник остаётся непредсказуемым.

> [!question] 3. Как обеспечить referential integrity?
> [!success]- Ответ
> Сначала генерируй dimensions (customers, products), сохрани list of IDs, дальше facts — `random.choice(customer_ids)`. Никогда не генерируй FK через Faker без проверки членства.

> [!question] 4. Зачем неравномерное распределение по странам / часам?
> [!success]- Ответ
> Тестировать pipeline на реалистичных перекосах. Skew, peak hours, seasonality — production будет такой же. Uniform random не ловит баги, которые ловит Pareto.

> [!question] 5. Почему partitioning by `order_date` сразу при генерации?
> [!success]- Ответ
> Чтобы на этих данных можно было сразу учиться partition pruning, incremental загрузке, backfill. Один файл на 300k строк — нерелевантный sandbox.

> [!question] 6. Почему `uuid.uuid4()` не подходит для seeded synthetic?
> [!success]- Ответ
> uuid4 использует системную энтропию, не контролируется через seed. Используй `uuid.UUID(int=rng.getrandbits(128))` для воспроизводимости.

> Confidence после: __ / 5
