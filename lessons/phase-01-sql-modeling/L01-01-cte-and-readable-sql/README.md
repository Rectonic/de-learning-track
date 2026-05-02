---
lesson_code: L01-01
phase: 1
order: 1
title: CTE и читаемость SQL
duration_hours: 1.5
prerequisites: [L00-03]
project: P1
artifacts:
  - sql/refactor-nested-to-cte.sql (до/после)
  - правила «один CTE = одна осмысленная сущность»
  - запрос Retail 360 «топ-10 SKU по стране за квартал» в CTE-форме
tags: [sql, cte, readability, refactoring]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> Аналитики часто пишут SQL как одну гигантскую вложенную subquery. Это работает, но не масштабируется по людям: через месяц ты не понимаешь свой код, через 3 — вся команда боится трогать. CTE (`WITH ... AS`) — это **«функция в SQL»**: декомпозиция логики на именованные шаги.

## Outcomes

После урока ты:
1. Превращаешь любой nested-subquery-запрос в CTE-цепочку и обратно.
2. Применяешь правило «один CTE = одна именованная сущность с понятным грейном».
3. Понимаешь, **когда CTE становится анти-паттерном** (перформанс).
4. Пишешь Retail 360 запрос «топ-10 SKU по стране за квартал» в чистой CTE-форме.
5. Используешь `MATERIALIZED` / `NOT MATERIALIZED` хинты в Postgres 12+.

## Prerequisites

- [[L00-03-duckdb-postgres-sandbox]] — нужны Postgres + DuckDB с Retail 360 данными.

## Map к каркасу

- [[01_COURSE_MAP]] → Phase 1, неделя 2.
- [[02_PROJECT_CATALOG]] → P1 Analytical DWH.

## Концепт

> [!abstract] Mental model
> CTE — это **переменная для подзапроса с осмысленным именем**. SELECT-запрос читается сверху вниз как pipeline, где каждая ступень — отдельная сущность с грейном.

### Анатомия

```sql
WITH
orders_2026q1 AS (
    SELECT * FROM orders
    WHERE order_ts >= '2026-01-01' AND order_ts < '2026-04-01'
),
orders_with_country AS (
    SELECT o.*, c.country
    FROM orders_2026q1 o
    JOIN customers c USING (customer_id)
),
top_skus_per_country AS (
    SELECT country, sku, sum(amount_cents) AS rev_cents,
           row_number() OVER (PARTITION BY country ORDER BY sum(amount_cents) DESC) AS rk
    FROM orders_with_country o
    JOIN order_items oi USING (order_id)
    JOIN products p USING (product_id)
    GROUP BY country, sku
)
SELECT country, sku, rev_cents / 100.0 AS rev
FROM top_skus_per_country
WHERE rk <= 10
ORDER BY country, rk;
```

### Правила хорошего CTE

1. **Имя — существительное с грейном.** `orders_2026q1` — не `tmp1`, не `step2`.
2. **Один CTE = один смысл.** Не смешивай фильтр и join в одном CTE с `top_revenue_thing`.
3. **Не вкладывай SELECT-в-SELECT внутри CTE.** Если хочется — это ещё один CTE.
4. **Финальный SELECT — тонкий.** Только проекция и фильтр; вся бизнес-логика в CTE.
5. **Комментарий поверх CTE, если бизнес-смысл не очевиден.** Не «-- joins customers», а «-- only completed orders, returns excluded».

### Когда CTE — анти-паттерн

В Postgres до 12 CTE были **optimization fence** — оптимизатор не мог пушить предикаты внутрь CTE. С 12 версии добавили `NOT MATERIALIZED` (и default — auto). Но:
- Если CTE используется **дважды** в запросе — оптимизатор может **дважды** материализовать его. Решение: либо `NOT MATERIALIZED` хинт, либо переписать через temp table / CREATE TABLE AS.
- Длинная цепочка CTE с GROUP BY на каждом шаге может быть медленнее одного большого SELECT с window functions. Профилируй (`EXPLAIN ANALYZE`).

### CTE vs subquery vs view vs temp table

| Конструкция | Когда | Преимущества | Минусы |
|---|---|---|---|
| Subquery | один раз, простая логика | компактно | нечитаемо при 3+ уровнях |
| **CTE** | сложная логика, читаемость | как pipeline | возможный optim fence |
| View | переиспользование между запросами | DRY | привязка к схеме, миграции |
| Temp table / `CREATE TABLE AS` | один CTE используется 3+ раз / большие данные | контроль материализации | ручная очистка, не композируется |
| Materialized view | дорогой запрос, читают часто | готовый results | требует refresh, lag |

## Шаги

1. Открой `sandbox/templates/before.sql` — там уродливый nested-запрос.
2. Перепиши его в `solution/after.sql` через CTE по правилам выше.
3. Прогон `EXPLAIN ANALYZE` обоих вариантов в Postgres — сравни время.
4. Реши `exercises/01-top-skus-by-country.md` — Retail 360 запрос с нуля.
5. Решение положи в `solution/top-skus-by-country.sql`.
6. Закоммить: `feat(sql): refactor nested subquery to CTE; add top-skus query`.

## Interactive scenario

> [!warning] Сценарий
> Аналитик прислал тебе SQL на 130 строк с 5 уровнями вложенных подзапросов. Запрос работает, но коллега не может найти баг в фильтре. Что делаешь, в каком порядке?

> [!success]- Разбор
> 1. **Не дебагай вложенный запрос** — рефактори его в CTE сначала. Часто баг становится очевидным после декомпозиции.
> 2. Каждый уровень subquery → отдельный CTE с именем-сущностью.
> 3. Прогон `SELECT * FROM <cte_name> LIMIT 10` после каждого CTE — проверка грейна и cardinality.
> 4. После рефакторинга 90% багов всплывают сами.
> 5. Если не всплыл — теперь ты можешь точечно вставить фильтр в нужный CTE и тестировать.
> Урок: рефакторинг — это не «после фикса», это **способ найти фикс**.

## AI prompts

> [!example] Refactor request
> «Вот SQL [код]. Перепиши его в CTE-форму, где каждый CTE имеет имя-существительное с грейном (например, `orders_2026q1`, не `step1`). Добавь короткий комментарий поверх каждого CTE — что он делает в бизнес-смысле. Не упрощай логику — только перенос.»

> [!example] Find the bug
> «Вот SQL [код], результат не сходится с ожиданием [описание]. Перепиши в CTE-форму, потом по каждому CTE объясни expected grain и cardinality. Где скорее всего баг?»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]]. 7 карточек: CTE-структура, имя-сущность, optim-fence, NOT MATERIALIZED, CTE vs view vs temp.

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
retail-360-data-platform/
  sql/refactor-nested-to-cte.sql    # before/after
  sql/top-skus-by-country.sql       # Retail 360 канон
```

## Exit criteria

- [ ] Можешь переписать любой 3-уровневый nested-subquery в CTE за 5 минут.
- [ ] Знаешь, когда CTE — optim-fence, и как обойти.
- [ ] Запрос «топ-10 SKU по стране за квартал» работает в Postgres И в DuckDB на Retail 360.

## Spaced repetition

- **D1:** возьми один SQL из своего старого проекта/работы — рефактори в CTE.
- **D7:** напиши 3-CTE цепочку для произвольной задачи без подсматривания.
- **D30:** покажи коллеге CTE-запрос, объясни смысл каждого имени за 30 секунд.
