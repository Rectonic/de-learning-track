# Quiz — L01-07 EXPLAIN и query plan

> Confidence до: __ / 5

> [!question] 1. В каком порядке читается план Postgres?
> [!success]- Ответ
> Снизу вверх. Листья — базовые сканы таблиц, корень — финальный результат. Внутри узла читай слева направо, но строки данных текут от детей к родителю.

> [!question] 2. Чем отличается `EXPLAIN` от `EXPLAIN ANALYZE`?
> [!success]- Ответ
> `EXPLAIN` — только оценка планировщика (cost, estimated rows), запрос **не выполняется**. `EXPLAIN ANALYZE` реально выполняет запрос и добавляет actual time, actual rows, loops. Внимание: ANALYZE на UPDATE/DELETE действительно меняет данные.

> [!question] 3. Что значит большое расхождение между estimated rows и actual rows?
> [!success]- Ответ
> Статистика планировщика устарела или некорректна. Это приводит к неоптимальному плану (например, выбирает Nested Loop, думая что rows=10, а их 10000). Лечим `ANALYZE table;` или `CREATE STATISTICS` для multi-column correlations.

> [!question] 4. Когда индекс не помогает?
> [!success]- Ответ
> Несколько случаев: (1) функция/выражение на колонке (`WHERE date_trunc('day', ts) = ...` — нужен expression index); (2) `LIKE '%foo%'` (leading wildcard); (3) `OR` по двум разным колонкам без bitmap или composite; (4) low selectivity — Postgres решает что Seq Scan дешевле; (5) тип не совпадает (implicit cast); (6) маленькая таблица — Seq Scan действительно дешевле.

> [!question] 5. Чем Hash Join отличается от Nested Loop?
> [!success]- Ответ
> Hash Join строит хеш-таблицу из меньшей стороны и сканирует большую один раз — стоимость ~O(N+M). Nested Loop для каждой строки внешней стороны делает поиск во внутренней — O(N×M); хорош только когда внешняя сторона маленькая, а внутренняя имеет индекс по join-ключу.

> [!question] 6. Что такое BUFFERS в плане?
> [!success]- Ответ
> Сколько страниц прочитано из shared buffers (cache) vs read (с диска). `shared hit` — попали в кэш. `shared read` — пошли на диск. `temp read/written` — spill из памяти на диск (обычно из-за work_mem). Если `read >> hit`, запрос cold; если `temp` есть, не хватает памяти.

> [!question] 7. Почему `LIMIT 10` без правильного индекса всё ещё медленный?
> [!success]- Ответ
> `LIMIT` применяется в самом конце. Если перед ним есть `Sort` без индекса — Postgres всё равно отсортирует **все** строки и потом возьмёт 10. Индекс по полю сортировки (`ORDER BY amount DESC`) превращает Sort в Index Scan и LIMIT может остановиться после первых 10 строк.

> [!question] 8. Что показывает `loops` в `EXPLAIN ANALYZE`?
> [!success]- Ответ
> Сколько раз узел был вызван. В Nested Loop внутренний узел исполняется N раз = столько строк во внешнем. `actual time = X..Y rows=Z loops=N` означает: суммарное время = (Y-X) × N (приблизительно). Часто причина медленности — высокий loops × средний actual time, не сам actual time.

> [!question] 9. Как заставить Postgres использовать индекс если он его игнорирует?
> [!success]- Ответ
> Сначала разобраться **почему** игнорирует — обычно есть причина. Проверки: `ANALYZE table` (свежие статы), `enable_seqscan = off` (только для эксперимента, не в проде), посмотреть selectivity (если фильтр выбирает >5–10% таблицы — Seq Scan действительно быстрее). Если индекс реально нужен — переписать предикат, добавить partial index, или composite index с правильным порядком колонок.

> [!question] 10. Какой tool парсит EXPLAIN JSON и визуализирует план?
> [!success]- Ответ
> [explain.dalibo.com](https://explain.dalibo.com) — open-source визуализация Postgres планов. Принимает JSON или text. Цветом подсвечивает дорогие узлы и расхождение estimated/actual. Альтернатива — [explain.depesz.com](https://explain.depesz.com). Для AWS RDS есть Performance Insights.

> Confidence после: __ / 5
> Ошибки → перенеси в `anki.csv` как failure-mode и в [[80_Gap Log]].
