---
lesson_code: L01-07
phase: 1
order: 7
title: EXPLAIN и query plan — читаем что делает Postgres
duration_hours: 2
prerequisites: [L01-01, L00-03]
project: P1
artifacts: [explain-before-after.md, slow-query-fixed.sql]
tags: [sql, postgres, explain, query-plan, performance, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Без `EXPLAIN` ты пишешь SQL вслепую: один запрос «вроде работает» 2 секунды, другой «вроде работает» 30 минут на тех же данных. Чтение плана — это разница между «сделал что просили» и «понимаю, что произойдёт на 100M строк». Это первый инструмент, к которому DE тянется на любой производительный инцидент.

## Outcomes

После урока ты можешь:
1. Запустить `EXPLAIN`, `EXPLAIN ANALYZE`, `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)` и понимать, чем они отличаются.
2. Прочитать план снизу вверх и определить дорогой узел (Seq Scan vs Index Scan, Hash Join vs Nested Loop, Sort, Aggregate).
3. Распознать три самых частых проблемы: full scan вместо index scan, неправильный порядок join, отсутствие сужающего predicate push-down.
4. По плану предсказать, какой индекс или какое переписывание запроса даст ускорение.
5. Проверить эффект через `EXPLAIN ANALYZE` до и после, измеряя `actual time` и `buffers`.

## Prerequisites

- [[L01-01-cte-and-readable-sql]] — без читаемого SQL читать план невозможно.
- [[L00-03-duckdb-postgres-sandbox]] — Postgres локально, тестовые данные Retail 360.

## Map к каркасу

- [[01_COURSE_MAP#Phase 01 — SQL & Modeling|01_COURSE_MAP § Phase 01]]
- [[02_PROJECT_CATALOG#P1 — Analytical DWH|P1]] — performance-инцидент — естественная часть приёмки P1.
- [[03_REINFORCEMENT_SYSTEM#failure-mode карточки|03_REINFORCEMENT_SYSTEM]] — типичные ошибки чтения плана.

## Концепт

> [!abstract] Mental model
> План — это **дерево исполнения**. Корень = финальный результат, листья = базовые сканы таблиц. Postgres читает план **снизу вверх**: сначала листья, потом join'ы, потом aggregations, потом sort/limit. Каждый узел имеет `cost` (оценка планировщика) и, при `ANALYZE`, `actual time` + `rows`. Большое расхождение между **estimated rows** и **actual rows** — главный сигнал «статистика вранёт, надо `ANALYZE` или переписывать».

### Что показывает `EXPLAIN`

| Команда | Что делает | Когда использовать |
|---|---|---|
| `EXPLAIN q` | оценка плана **без выполнения** | мгновенно, для тяжёлых запросов |
| `EXPLAIN ANALYZE q` | реально выполняет + actual time | для проверки гипотез |
| `EXPLAIN (ANALYZE, BUFFERS) q` | + IO в shared/local buffers | для disk-bound запросов |
| `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) q` | для парсинга / [explain.dalibo.com](https://explain.dalibo.com) | для шаринга и визуализации |

> [!warning] `EXPLAIN ANALYZE` реально выполняет запрос
> На `UPDATE`/`DELETE` он действительно меняет данные. Оборачивай в `BEGIN; ... ROLLBACK;` если не хочешь применять.

### Анатомия плана

```
Limit  (cost=12345.67..12345.89 rows=10 width=64)
  ->  Sort  (cost=12345.67..12567.89 rows=88888 width=64)
        Sort Key: amount DESC
        ->  Hash Join  (cost=234.56..11000.00 rows=88888 width=64)
              Hash Cond: (o.customer_id = c.customer_id)
              ->  Seq Scan on orders o  (cost=0.00..9000.00 rows=500000 width=32)
              ->  Hash  (cost=200.00..200.00 rows=10000 width=32)
                    ->  Seq Scan on customers c  (cost=0.00..200.00 rows=10000 width=32)
```

Читаем снизу вверх: сначала сканируем `customers` (10k строк), строим hash, потом сканируем `orders` (500k), join'им, сортируем, обрезаем `LIMIT 10`. **Дорогой узел тут — Sort**, потому что он сортирует все 88k результатов чтобы вернуть 10. Index по `amount DESC` мог бы заменить Sort на Index Scan.

### Топ-3 проблемы в Postgres плане

1. **Seq Scan где должен быть Index Scan.** Признак: `rows` большой, фильтр узкий, индекс есть, но не используется. Часто из-за функции на колонке (`WHERE date_trunc('day', ts) = ...`), `OR` через две колонки, или планировщик считает таблицу маленькой и сканирует целиком.
2. **Nested Loop с большим внешним table.** В плане видно `Nested Loop -> Seq Scan (rows=1M)` — это будет 1M iterations × inner cost. Если inner — Index Scan, ок. Если inner — Seq Scan, катастрофа.
3. **Estimated vs actual rows расходятся в 100×.** `rows=10` оценено, `actual rows=10000` — статистика устарела или скоррелирована хуже, чем думает планировщик. Лечим: `ANALYZE table;` или `CREATE STATISTICS` для multi-column correlation.

## Шаги

1. **Подними sandbox.** `cd sandbox && make up && make seed`.
2. **Прочитай два плана:** `templates/01-baseline.sql` (быстрый) и `templates/02-slow-query.sql` (медленный). Сделай `EXPLAIN ANALYZE` для каждого, запиши план.
3. **Найди узкое место** в slow query. Подсказки в комментариях. Это либо missing index, либо плохой порядок CTE, либо функция на колонке.
4. **Применяй фикс** из `templates/03-fix.sql`. Снова `EXPLAIN ANALYZE`, сравни actual time.
5. **Документируй** в `exercises/01-explain-before-after.md`: вставь оба плана, отметь что изменилось, объясни **почему** (не «стало быстрее», а «Seq Scan заменён на Index Scan, потому что …»).

## Interactive scenario

> [!warning] Сценарий
> Аналитик жалуется: запрос «топ-10 продуктов по выручке за последний месяц» работает 47 секунд на orders в 5M строк. Ты делаешь `EXPLAIN ANALYZE`. План показывает: Seq Scan на orders (5M rows), HashAggregate, Sort, Limit. Никаких индексов на orders.order_ts.
>
> **Что ты делаешь?**

> [!success]- Решение
> Шаг 1: подтверждаем гипотезу. `actual time` на Seq Scan ≈ 40 сек из 47 — да, скан главный bottleneck.
>
> Шаг 2: смотрим predicate. Если `WHERE order_ts >= now() - interval '30 days'` — это sargable, индекс по `order_ts` (btree) даст Index Scan. Если `WHERE date_trunc('month', order_ts) = ...` — функция на колонке, обычный индекс не поможет; либо expression index (`CREATE INDEX ON orders ((date_trunc('month', order_ts)))`), либо переписать предикат как range.
>
> Шаг 3: создаём `CREATE INDEX idx_orders_order_ts ON orders(order_ts);`. После — `EXPLAIN ANALYZE` снова. Должно быть Index Scan + Bitmap Heap Scan, actual time на сканы упадёт до десятков ms. Если нет — посмотри на `pg_stat_user_indexes`, может, статистика устарела (`ANALYZE orders;`).
>
> Шаг 4: запиши все три замера и план в gap log. Это твой playbook на следующий performance-тикет.

## AI prompts

> [!example] Socratic check
> «Я вижу в плане Hash Join с Seq Scan на orders (5M rows) как outer и Index Scan на customers как inner. Дорогой узел — Sort после join. Я хочу убрать Sort через индекс. **Не говори решение** — задай 3 вопроса, чтобы я понял, поможет ли тут индекс или надо переписать запрос».

> [!example] Senior review
> «Вот план до и после фикса. Я добавил `CREATE INDEX … (order_ts, customer_id);`. Цель — ускорить запрос. Дай review: (1) корректен ли индекс по составу колонок и порядку, (2) что я мог упустить, (3) какие side effects (write amplification, размер). Будь жёстким, не одобряй из вежливости».

## Quiz

→ [[quiz]]

## Anki

→ `anki.csv`. Deck: `DE::Phase01::SQL`.

## External repos

→ [[external-repos]]

## Project artifact

В `retail-360-data-platform/docs/explain-playbook.md` накапливай реальные before/after: один план = одна запись с (1) запрос, (2) план до, (3) гипотеза, (4) фикс, (5) план после, (6) выигрыш. После 5–10 кейсов — это твой переносной DE-skill.

## Exit criteria

- [ ] Могу прочитать план Postgres без подсказки.
- [ ] Знаю отличие cost vs actual time vs rows vs buffers.
- [ ] На примере slow-query из templates понимаю **почему** фикс ускорил, а не «оно стало быстрее».
- [ ] Записал хотя бы 1 explain-before-after в `docs/explain-playbook.md`.

## Spaced repetition

- D1: пересдай quiz, если меньше 8/10 — повтор анатомии плана.
- D7: возьми один свой запрос из работы, сделай EXPLAIN ANALYZE, запиши в playbook.
- D30: попробуй прочитать план без шпаргалки и предсказать, что fix-индекс сделает с временем (±50%).
