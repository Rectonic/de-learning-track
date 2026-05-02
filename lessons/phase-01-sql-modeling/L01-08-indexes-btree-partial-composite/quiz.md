# Quiz — L01-08 Indexes

> Confidence до: __ / 5

> [!question] 1. Какой тип индекса в Postgres покрывает 95% случаев?
> [!success]- Ответ
> btree — равенство и range на любых сравнимых типах. hash — почти всегда хуже btree, остальные (GIN, GiST, BRIN) — для специальных задач.

> [!question] 2. Какое правило для порядка колонок в composite index?
> [!success]- Ответ
> Equality сначала, range после. Самая селективная и часто фильтруемая колонка — первой. `WHERE a = X AND b BETWEEN ...` → индекс `(a, b)`, не `(b, a)`.

> [!question] 3. Чем partial index отличается от обычного?
> [!success]- Ответ
> Содержит только строки, удовлетворяющие WHERE условию. Меньше места, быстрее на запись (обновляется только для matching). Используется только если запрос содержит **точно тот же** предикат.

> [!question] 4. Что такое covering index и зачем INCLUDE?
> [!success]- Ответ
> Индекс с дополнительными колонками в leaf-level (`INCLUDE (col1, col2)`). Позволяет index-only scan — план получает значения без heap-fetch. Условие: visibility map свежая (нужен VACUUM).

> [!question] 5. Когда индекс не используется даже если есть?
> [!success]- Ответ
> (1) Selectivity > 5–10% — Seq Scan дешевле; (2) функция на колонке без expression index; (3) implicit cast по типу; (4) маленькая таблица; (5) устаревшие статы (нужен ANALYZE); (6) leading wildcard в LIKE.

> [!question] 6. Что такое write amplification?
> [!success]- Ответ
> Каждый INSERT/UPDATE/DELETE обновляет таблицу + ВСЕ индексы по таблице. 10 индексов = ~10× работы на запись. Поэтому в OLTP ограничивают число индексов, в analytics-tables можно больше.

> [!question] 7. Когда BRIN лучше btree?
> [!success]- Ответ
> Очень большие append-only таблицы с естественной кластеризацией по индексируемой колонке (timeseries по timestamp). BRIN хранит min/max по блокам — экономит 100× памяти. Не подходит, если данные не упорядочены физически.

> [!question] 8. Как найти неиспользуемые индексы?
> [!success]- Ответ
> Запрос к `pg_stat_user_indexes` где `idx_scan = 0` (после длительного uptime). Учитывай: (1) нужен месяц+ статистики; (2) индексы для UNIQUE constraint трогать нельзя; (3) индексы для FK — Postgres сам не создаёт, но они нужны для каскадов.

> [!question] 9. Чем `CREATE INDEX` опаснее `CREATE INDEX CONCURRENTLY`?
> [!success]- Ответ
> Обычный CREATE INDEX берёт SHARE lock — блокирует записи на время построения. На больших таблицах это часы downtime. CONCURRENTLY строит без блокировки, но дольше и может оставить «invalid» индекс при ошибке (нужно DROP + retry).

> [!question] 10. Сколько индексов слишком много?
> [!success]- Ответ
> Зависит от workload: на write-heavy OLTP больше 5–7 на таблицу — обычно повод задуматься. На analytics/DWH таблицах можно 10–15, но всё равно стоит делать audit `pg_stat_user_indexes` ежеквартально и удалять unused. Каждый индекс — это контракт «этот запрос важен», и контракт должен подтверждаться актуальной статистикой использования.

> Confidence после: __ / 5
