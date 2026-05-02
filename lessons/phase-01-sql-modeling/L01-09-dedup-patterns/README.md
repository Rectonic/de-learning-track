---
lesson_code: L01-09
phase: 1
order: 9
title: Dedup patterns с window functions
duration_hours: 1.5
prerequisites: [L01-03]
project: P1
artifacts: [dedup-orders.sql, dedup-decision-tree.md]
tags: [sql, dedup, window-functions, idempotency, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> В реальных пайплайнах **дубликаты — норма**: at-least-once delivery в Kafka, retry'и в API, повторные дампы из source. DE, который не умеет надёжно дедуплицировать, либо считает выручку дважды, либо тонет в `DISTINCT` поверх каждого запроса. Этот урок учит распознать тип дубля и выбрать правильный паттерн (NOT строго `DISTINCT`).

## Outcomes

После урока ты можешь:
1. Различать 4 типа дублей: точный, soft (с минорными изменениями), late update (новая версия той же строки), and same key с другим бизнес-значением.
2. Использовать `ROW_NUMBER() OVER (PARTITION BY key ORDER BY tiebreaker)` для дедупликации с детерминированным выбором.
3. Понимать почему `SELECT DISTINCT` редко правильный ответ.
4. Применять `QUALIFY` (DuckDB / Snowflake / BigQuery) или CTE-фильтр для Postgres.
5. Документировать tiebreaker rule как часть data contract.

## Prerequisites

- [[L01-03-window-functions-running-totals]] — window functions знакомы.

## Концепт

> [!abstract] Mental model
> Дедупликация — это **выбор представителя** из группы строк с одинаковым ключом. Нужно ответить на 2 вопроса: (1) что есть «ключ» (часто не PK базы, а business key); (2) какое правило выбора одного из дублей (latest by `updated_at`? source priority? row with non-null value?). Без этих двух решений `DISTINCT` — это просто молчаливое сокрытие проблемы.

### 4 типа дублей

| Тип | Пример | Стратегия |
|---|---|---|
| **Exact duplicate** | две идентичные строки из-за retry producer'а | `DISTINCT` или `GROUP BY` всеми колонками |
| **Soft duplicate** | две строки с одним order_id, но разный `loaded_at` | `ROW_NUMBER()` partition by order_id, order by loaded_at DESC |
| **Late update** | строка пришла дважды, вторая — обновление | `ROW_NUMBER()` partition by PK, order by updated_at DESC |
| **Conflicting** | две строки с одним business key, но разный amount | **бизнес-решение** — какой источник priority, или ошибка ingestion |

### Канонический паттерн

```sql
WITH ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY updated_at DESC, loaded_at DESC, source_priority ASC
        ) AS rn
    FROM raw_orders
)
SELECT *
FROM ranked
WHERE rn = 1;
```

**Tiebreaker chain** (порядок ORDER BY) — это явно зафиксированный data contract:
1. updated_at DESC — самое свежее.
2. loaded_at DESC — если updated_at одинаков (батч пришёл дважды).
3. source_priority ASC — если оба совпадают, доверяем «золотому» источнику.

> [!warning] DISTINCT часто неправильный ответ
> `SELECT DISTINCT order_id, ...` убирает дубли только если **все** колонки совпадают. Но реальные дубли отличаются на колонке (timestamp, source_id), которую ты не трогаешь — DISTINCT их не схлопнет. Хуже: DISTINCT по подмножеству колонок (синтаксически невозможно в стандарте, но люди пытаются делать через GROUP BY) теряет данные.

### QUALIFY — синтаксический сахар

В DuckDB / Snowflake / BigQuery / Databricks SQL есть `QUALIFY`:
```sql
SELECT *
FROM raw_orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1;
```
В Postgres `QUALIFY` нет — пиши через CTE как выше.

### Idempotent dedup в pipeline

Дедуп — часть **idempotency policy** (см. [[L02-02-idempotency-and-manifest]]):
- Ingestion → пишем raw как есть, с `loaded_at` и `source_id`.
- Bronze → `dedup` из raw по business key, получаем «текущий снимок».
- Silver → бизнес-логика поверх dedup'нутого bronze.

## Шаги

1. **Подними sandbox** (`make up && make seed-dups`).
2. **`templates/01-types-of-dups.sql`** — увидь 4 типа на примере fixtures.
3. **`templates/02-row-number-pattern.sql`** — канонический паттерн с tiebreaker chain.
4. **`templates/03-not-distinct.sql`** — антипаттерн с `DISTINCT` и почему он ломается.
5. **Заполни `exercises/01-dedup-decision-tree.md`** — дерево решений «что за дубли → какой паттерн».

## Interactive scenario

> [!warning] Сценарий
> Ingestion API заказов делает retry при таймаутах. В bronze.orders видны 12 случаев, когда один order_id приходит дважды с разницей в 200 мс. По бизнес-логике — это один заказ. Какой правильный dedup?

> [!success]- Решение
> Tiebreaker chain: `ORDER BY updated_at DESC, loaded_at DESC, source_id ASC`.
>
> 1. `updated_at` сначала — на случай, если retry содержал обновлённый payload.
> 2. `loaded_at` — последняя успешно загруженная попытка.
> 3. `source_id` — детерминистский tiebreaker если оба совпадают (важно для воспроизводимости).
>
> Запиши это правило в data contract `docs/data-contracts/orders.md`. Без contract разные потребители выберут разных «представителей» и получат расхождение метрик. Это причина 80% incident'ов класса «выручка не сходится».

## AI prompts

> [!example] Senior review
> «Я написал dedup для bronze.orders через `ROW_NUMBER() PARTITION BY order_id ORDER BY updated_at DESC`. Что я мог упустить? Перечисли 5 случаев, где этот паттерн всё ещё даст не-детерминистский результат».

## Quiz

→ [[quiz]]

## Anki

→ `anki.csv`. Deck: `DE::Phase01::SQL`.

## External repos

→ [[external-repos]]

## Project artifact

`retail-360-data-platform/docs/data-contracts/dedup-rules.md` — единый документ с tiebreaker'ами для каждой bronze-таблицы.

## Exit criteria

- [ ] Знаю 4 типа дублей и какой паттерн под какой.
- [ ] Понимаю почему `DISTINCT` редко правильный ответ.
- [ ] Написал dedup с tiebreaker chain для одной таблицы в sandbox.
- [ ] Зафиксировал dedup-rule в data contract документе.

## Spaced repetition

- D1: повтор tiebreaker chain.
- D7: возьми любую source-таблицу из работы и проверь, есть ли там дубли. Запиши паттерн.
- D30: проверь dedup-rules в проекте — все ли still match реальности.
