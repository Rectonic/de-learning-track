# Exercise 01 — Before/After explain log

Шаблон записи для `retail-360-data-platform/docs/explain-playbook.md`. Заполняй для каждого performance-кейса.

---

## Запись 1: топ-10 SKU за месяц

**Дата:** 2026-04-28
**Контекст:** аналитик жалуется, что dashboard «топ-10 SKU за месяц» грузится 47 секунд.
**Запрос (до):**
```sql
-- из 02-slow-query.sql
```

**План до (актуальные числа из EXPLAIN ANALYZE):**
```
<вставь сюда>
```
**Гипотеза:** `date_trunc` делает индекс бесполезным; добавлен implicit cast в predicate; нет partial index по status='completed'.

**Фикс:**
1. `CREATE INDEX idx_orders_order_ts ON orders(order_ts);`
2. Переписан predicate: `order_ts >= date_trunc('month', now()) AND order_ts < ... + 1 month`.
3. (опц.) `CREATE INDEX … WHERE status = 'completed';` — partial.

**План после:**
```
<вставь сюда>
```

**Выигрыш:** actual time с 47s → 230ms (200×). Buffers: shared read с 8000 страниц → 12.

**Side effects / то, на что обратить внимание:**
- Индекс idx_orders_order_ts увеличит write amplification на INSERT/UPDATE (~5–10%). Допустимо для analytics workload.
- Partial index экономит место (~30%), но мёртвый если изменится set допустимых статусов.

**Ссылки:**
- Use the Index, Luke § «Where clauses»: https://use-the-index-luke.com/sql/where-clause
- Postgres docs § indexes: https://www.postgresql.org/docs/current/indexes.html

---

## Запись 2 (твоя)

Сделай свой EXPLAIN-кейс из реальной работы (или из L01-08, когда будешь там). Тот же шаблон.
