# Quiz — L06-03 Sensors & Datasets

> Confidence до: __ / 5

> [!question] 1. `poke` vs `reschedule` vs `deferrable=True`?
> [!success]- Ответ
> poke — держит worker slot между проверками (только короткие ожидания). reschedule — освобождает slot, перепланируется (долгие ожидания, но всё ещё ест scheduler). deferrable=True — async через triggerer, не ест workers, default для prod.

> [!question] 2. Что такое worker starvation в контексте sensors?
> [!success]- Ответ
> Когда poke-sensors заняли все worker slots, новые задачи не могут стартовать. Решение: deferrable=True или reschedule mode.

> [!question] 3. Dataset vs Sensor — главная разница?
> [!success]- Ответ
> Dataset — декларативный артефакт, downstream DAG триггерится автоматически когда producer пишет outlets. Sensor — активный поллинг условия. Dataset для inter-DAG связей внутри Airflow; Sensor для внешних событий.

> [!question] 4. Producer пишет outlets, но consumer не триггерится. Причины?
> [!success]- Ответ
> 1) Producer task не SUCCESS (skipped/failed). 2) Consumer DAG не активирован. 3) Schedule consumer'а не [Dataset], а cron. 4) Dataset URI расходится символ-в-символ.

> [!question] 5. Когда `ExternalTaskSensor` всё ещё имеет смысл?
> [!success]- Ответ
> Legacy-проекты на Airflow <2.4 без Datasets. В новых — Datasets лучше: декларативно, видно в UI, нет проблемы с execution_date alignment.

> [!question] 6. Один Dataset → сколько consumer DAG'ов?
> [!success]- Ответ
> Любое количество. Также downstream может ждать комбинацию `[D1, D2]` — это AND (оба должны обновиться). Это и есть превращение Airflow в event-driven оркестратор.

> Confidence после: __ / 5
