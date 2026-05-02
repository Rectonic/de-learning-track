---
lesson_code: L01-08
phase: 1
order: 8
title: Indexes — btree, partial, composite, covering
duration_hours: 2
prerequisites: [L01-07]
project: P1
artifacts: [index-experiments.sql, index-decision-log.md]
tags: [sql, postgres, indexes, performance, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Индекс — это **trade-off**, а не магия. Каждый индекс ускоряет одни запросы и замедляет любую запись. DE, который раздаёт индексы по принципу «вроде должен помочь», создаёт долгий технический долг: write amplification, занятое место, неактуальные статы. Этот урок учит выбирать индекс осознанно — именно ту форму (btree, partial, composite, covering, expression), которая решает конкретный workload.

## Outcomes

После урока ты можешь:
1. Выбрать тип индекса (btree, hash, GIN, GiST, BRIN) под характер данных и запросов.
2. Спроектировать composite index с правильным порядком колонок.
3. Создать partial index для узкого workload (status = 'completed') и понимать, когда он экономит место vs ломает статистику.
4. Использовать covering index (`INCLUDE (...)`) для index-only scan.
5. Найти неиспользуемые индексы через `pg_stat_user_indexes` и удалить их.

## Prerequisites

- [[L01-07-explain-and-query-plan]] — без EXPLAIN ты не увидишь, использует ли индекс.

## Map к каркасу

- [[01_COURSE_MAP#Phase 01 — SQL & Modeling|01_COURSE_MAP § Phase 01]]
- [[02_PROJECT_CATALOG#P1 — Analytical DWH|P1]] — индексные ADR'ы — естественная часть P1.

## Концепт

> [!abstract] Mental model
> Индекс — это **второе хранилище данных**, отсортированное по колонке(ам). При записи Postgres обновляет и таблицу, и каждый индекс — отсюда write amplification. При чтении планировщик решает, дешевле ли пройти индекс (Random IO + heap fetch) или просто отсканировать таблицу (Sequential IO). Чем уже фильтр (selectivity ниже), тем выгоднее индекс.

### Типы индексов в Postgres (короткий справочник)

| Тип | Когда | Пример |
|---|---|---|
| **btree** | равенство и range на скалярных типах | 95% случаев в OLTP/analytics |
| **hash** | только равенство, очень редко | специальные случаи, обычно btree лучше |
| **GIN** | full-text, jsonb, arrays | поиск по `tags @> '{x}'` |
| **GiST** | геопространственные (PostGIS), range types | `tsrange` overlap |
| **BRIN** | очень большие append-only таблицы по timestamp | partitioned timeseries, экономит 100× памяти |

В этом курсе **btree** покрывает почти всё. GIN — для jsonb. BRIN — для гигантских timeseries.

### Composite (составной) — порядок колонок имеет значение

```sql
CREATE INDEX idx_orders_customer_ts ON orders(customer_id, order_ts);
```
Этот индекс работает для:
- `WHERE customer_id = 42` ✅
- `WHERE customer_id = 42 AND order_ts >= '2026-04-01'` ✅ (полное использование)
- `WHERE order_ts >= '2026-04-01'` ❌ (skip scan только в новых Postgres 15+, и то ограничен)

**Правило:** ставь самую selective и часто фильтруемую колонку первой. Range-предикаты (`>=`, `BETWEEN`) ставь после equality.

### Partial — индекс только по подмножеству строк

```sql
CREATE INDEX idx_orders_active_ts
ON orders(order_ts)
WHERE status = 'completed';
```
Дешевле в памяти и быстрее на запись (обновляется только для matching rows). Но: планировщик использует его **только если запрос содержит точно тот же предикат** в `WHERE`. Полезно для горячих подмножеств (`is_deleted = false`, `status = 'active'`).

### Covering — index-only scan

```sql
CREATE INDEX idx_orders_ts_amount ON orders(order_ts) INCLUDE (amount_cents);
```
`INCLUDE` добавляет колонки в leaf-level индекса без участия в сортировке. Позволяет планировщику получить значение без heap-fetch — это **index-only scan** в плане. Условие: visibility map должна быть свежей (нужен периодический `VACUUM`).

### Expression — индекс по функции

```sql
CREATE INDEX idx_orders_month ON orders((date_trunc('month', order_ts)));
```
Используется когда переписать predicate нельзя. Дороже btree по обычной колонке (вычисление функции при записи).

### Когда индекс **вредит**

- Write-heavy таблица с 10+ индексами: каждый INSERT обновляет все 10.
- Selectivity > 5–10%: Seq Scan дешевле, индекс игнорируется → ты платишь за write, не получая read.
- Bloat: после массовых UPDATE/DELETE индекс распухает → `REINDEX CONCURRENTLY` или `pg_repack`.

## Шаги

1. **Подними sandbox** (тот же что в L01-07, расширенный).
2. **`templates/01-experiments.sql`** содержит 5 экспериментов: btree vs no-index, composite порядок колонок, partial vs full, covering vs heap fetch, GIN на jsonb. Запускай каждый, фиксируй `actual time` и `buffers` до и после.
3. **`templates/02-find-unused.sql`** — запрос к `pg_stat_user_indexes`, который показывает индексы с `idx_scan = 0`. Это кандидаты на удаление.
4. **Создай `exercises/01-index-decision-log.md`** для каждого индекса в твоём проекте: ADR с (1) какой запрос, (2) какой план до, (3) какой индекс выбран и почему, (4) trade-offs.

## Interactive scenario

> [!warning] Сценарий
> На orders 50M строк создан `CREATE INDEX ON orders(customer_id, status, order_ts);`. Пишут что три самых частых запроса: (a) `WHERE customer_id = X`; (b) `WHERE status = 'pending'`; (c) `WHERE order_ts >= now() - interval '7 days'`.
> Какой запрос индекс ускорит, какой нет, и сколько индексов в итоге нужно?

> [!success]- Решение
> (a) **Ускорит** — customer_id первая колонка, prefix match идеален. Index Scan.
>
> (b) **Скорее всего не ускорит** — composite не используется по второй колонке без первой. Postgres 15+ может сделать skip scan если customer_id низкая cardinality, но ставить на это нельзя. Нужен **отдельный** `CREATE INDEX ... ON orders(status) WHERE status = 'pending'` (partial — потому что pending мало, и таблица в основном completed).
>
> (c) **Не ускорит** по той же причине. Нужен `CREATE INDEX ... ON orders(order_ts)` отдельно. Partial по горячим status — лучше.
>
> Итого: 3 запроса = вероятно 3 разных индекса. Один composite не закроет всё. Записать ADR: «удаляем `(customer_id, status, order_ts)` потому что (b) и (c) его не используют, заменяем на 3 узких».

## AI prompts

> [!example] Senior review
> «Вот таблица orders на 50M, вот EXPLAIN трёх частых запросов, вот текущие 7 индексов. Дай review: какие индексы лишние (не используются или дублируют), каких не хватает, какой порядок колонок не оптимален. Покажи ожидаемый размер каждого индекса и write overhead. Будь жёстким».

> [!example] Threat model
> «Я хочу создать `CREATE INDEX CONCURRENTLY` на проде, таблица 100M, write rate 500/sec. Что может пойти не так? Перечисли 5 рисков и 5 mitigations».

## Quiz

→ [[quiz]]

## Anki

→ `anki.csv`. Deck: `DE::Phase01::SQL`.

## External repos

→ [[external-repos]]

## Project artifact

`retail-360-data-platform/docs/index-decision-log.md` — ADR-формат для каждого индекса. Растёт с каждой производственной задачей.

## Exit criteria

- [ ] Знаю 5 типов индексов и когда какой.
- [ ] Понимаю правило composite колонки order: equality first, range after.
- [ ] Создал минимум 1 partial и 1 covering index в sandbox, проверил план.
- [ ] Запустил `pg_stat_user_indexes` query, нашёл хотя бы один кандидат на удаление.

## Spaced repetition

- D1: повтор разницы btree vs partial vs composite vs covering.
- D7: на любом своём проекте — `pg_stat_user_indexes`, разобрать топ-3 неиспользуемых.
- D30: вернись к `index-decision-log.md` и проверь, остались ли trade-offs релевантны.
