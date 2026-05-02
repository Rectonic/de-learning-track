# Quiz — L07-04 Skew

> Confidence до: __ / 5

> [!question] 1. Симптомы skew в Spark UI?
> [!success]- Ответ
> Stage stuck at 99% (199/200). Max task duration >> median (10x+). Max shuffle read >> median. Один executor at 95% CPU, остальные idle. Eventually OOM или timeout.

> [!question] 2. Типичные причины skew?
> [!success]- Ответ
> NULL keys, 'unknown'/'default' values, power-law distribution (top 1% = 80% events), wrong partition key (status='paid' для 95% rows).

> [!question] 3. AQE skew-join handling — что делает?
> [!success]- Ответ
> Detect skew в runtime → split skewed partition на N → replicate other side. Включается через `spark.sql.adaptive.skewJoin.enabled=true`. Spark 3.0+ — первое решение для skew.

> [!question] 4. Salting — главная идея?
> [!success]- Ответ
> Hot key разделяется на N подключей: `key_0, key_1, ..., key_N`. Skewed side получает random salt. Other side replicate'ится N раз с каждым salt. Load balanced, но dim в N раз больше.

> [!question] 5. AQE не помог — что проверить?
> [!success]- Ответ
> 1) `skewedPartitionFactor` снизить (default 5 → 3). 2) `skewedPartitionThresholdInBytes` снизить (default 256MB → 64MB). 3) AQE только при shuffle — для broadcast join не помогает. 4) Проверь plan, что AQE сработал (SQL tab).

> [!question] 6. NULL keys в JOIN — лучшее решение?
> [!success]- Ответ
> Filter перед join: `fact.filter(col(key).isNotNull()).join(...)`. Если NULL имеют бизнес-смысл — отдельный path. Salting NULL'ов — overkill, фильтр проще.

> Confidence после: __ / 5
