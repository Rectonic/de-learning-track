---
lesson_code: L01-02
phase: 1
order: 2
title: Window functions — ranking
duration_hours: 2
prerequisites: [L01-01]
project: P1
artifacts:
  - sql/customer-rank.sql — клиенты по revenue с разными типами rank
  - сравнение row_number, rank, dense_rank, ntile
  - паттерн «топ-N в группе»
tags: [sql, window-functions, ranking]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> «Топ-N в группе», «процентили», «отнести клиента к 10% самых ценных» — без window functions это либо невозможно, либо требует self-join'ов на 100 строк. С ними — 5-7 строк SQL.

## Outcomes

После урока ты:
1. Различаешь `row_number()`, `rank()`, `dense_rank()`, `ntile(N)` — когда какой выбрать.
2. Понимаешь анатомию `OVER (PARTITION BY ... ORDER BY ...)` — три части и зачем каждая.
3. Реализуешь паттерн «топ-N клиентов в каждой стране» одним SELECT.
4. Используешь `ntile(10)` для построения децилей (классический скоринг клиентов).
5. Знаешь, когда window function неуместна (агрегат для всех, не «по группам»).

## Prerequisites

- [[L01-01-cte-and-readable-sql]].

## Концепт

> [!abstract] Mental model
> Window function — это **«агрегат, который возвращает строку, не группу»**. SQL смотрит на partition (группу), но возвращает значение на **каждой строке** этой группы. GROUP BY коллапсирует строки; window — нет.

### Анатомия

```sql
SELECT
    customer_id,
    country,
    total_revenue,
    row_number() OVER (PARTITION BY country ORDER BY total_revenue DESC) AS rk_in_country
FROM customer_revenue;
```

- `OVER` — что это window-функция.
- `PARTITION BY country` — внутри какой группы считать. Без `PARTITION BY` — одна группа на весь результат.
- `ORDER BY total_revenue DESC` — порядок строк внутри группы. Без — порядок не определён, ranking бесполезен.

### 4 функции ранжирования

| Функция | Поведение при ties | Пример (значения 100, 90, 90, 80) |
|---|---|---|
| `row_number()` | каждой строке уникальный номер | 1, 2, 3, 4 |
| `rank()` | tied → одинаковый ранг, **дырка** | 1, 2, 2, **4** |
| `dense_rank()` | tied → одинаковый ранг, **без дырок** | 1, 2, 2, 3 |
| `ntile(N)` | равные группы (квантили) | для N=4: 1, 2, 3, 4 |

> [!tip] Эвристика
> - **Топ-10** для отчёта → `row_number()` (отсекаем по ≤10, ties не важны).
> - **«Все, кто в топ-10 включая ties»** → `dense_rank()`.
> - **Honest ranking с дырками** → `rank()`.
> - **Дециль / квартиль / процентиль** → `ntile(10/4/100)`.

### Топ-N в группе — каноничный паттерн

```sql
WITH customer_rev AS (
    SELECT customer_id, country,
           sum(amount_cents) AS rev_cents
    FROM orders
    GROUP BY customer_id, country
),
ranked AS (
    SELECT *,
           row_number() OVER (PARTITION BY country ORDER BY rev_cents DESC) AS rk
    FROM customer_rev
)
SELECT customer_id, country, rev_cents / 100.0 AS rev
FROM ranked
WHERE rk <= 10
ORDER BY country, rk;
```

Без window functions: self-join + CORRELATED subquery — 30+ строк, медленно.

### Дециль клиентов (RFM-стиль)

```sql
SELECT
    customer_id,
    total_revenue,
    ntile(10) OVER (ORDER BY total_revenue DESC) AS revenue_decile
FROM customer_revenue;
```

`revenue_decile = 1` — топ-10% клиентов. Это база для retention/marketing-аналитики.

### Когда window function — НЕ инструмент

- Если нужен один агрегат для всех строк (`SELECT count(*) FROM ...`) — обычный `COUNT()`.
- Если нужно **сократить** строки — `GROUP BY`, не window.
- Если нужно сравнить с **другой таблицей** — JOIN, не window.
- Если порядок не определён (нет `ORDER BY` в OVER) — `row_number` даёт случайные результаты, плохо.

## Шаги

1. Прогон `templates/01-rank-types.sql` — увидишь разницу между 4 функциями на одной таблице.
2. Реши `exercises/01-top-customers-by-country.md`.
3. Реши `exercises/02-deciles.md`.
4. Закоммить: `feat(sql): customer ranking and deciles`.

## Interactive scenario

> [!warning] Сценарий
> Маркетинг просит: «дай нам топ-3 SKU в каждой категории по выручке, но если в категории 4 SKU имеют одинаковый ранг — включи всех». Что выбираешь?

> [!success]- Разбор
> `dense_rank()` + `WHERE rnk <= 3`. С `row_number()` ties будут отрезаны произвольно. С `rank()` — могут быть дырки и ты вернёшь 5 строк вместо 3, если 4-я связана с 3-й. `dense_rank` — единственный, кто соответствует требованию «включить всех в топ-3 уникальных значений выручки».

## AI prompts

> [!example] Choose the right window
> «Опиши задачу: [...]. Я думаю использовать window function. Уточни: row_number, rank, dense_rank или ntile? Объясни выбор и опиши edge case (ties). Дай 1 пример SQL.»

> [!example] Refactor self-join to window
> «Вот SQL с self-join для top-N в группе [код]. Перепиши через window function. Сравни читаемость и производительность.»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]]. 8 карточек.

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
retail-360-data-platform/
  sql/customer-rank.sql       # топ-10 клиентов по странам
  sql/customer-deciles.sql    # ntile(10) для retention
```

## Exit criteria

- [ ] Объяснишь разницу row_number / rank / dense_rank / ntile за 60 сек.
- [ ] Запрос «топ-N в группе» пишешь без подсматривания за 3 минуты.
- [ ] Знаешь, когда `dense_rank` обязателен.

## Spaced repetition

- **D1:** напиши топ-5 продуктов в каждой категории по 3 разным window-функциям.
- **D7:** объясни коллеге за 90 секунд: что такое OVER (PARTITION BY ... ORDER BY ...).
- **D30:** реши interview-задачу «найди второй по величине salary в каждом отделе».
