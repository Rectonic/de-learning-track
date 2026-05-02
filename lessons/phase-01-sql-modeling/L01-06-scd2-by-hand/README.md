---
lesson_code: L01-06
phase: 1
order: 6
title: SCD type 2 руками на SQL
duration_hours: 2
prerequisites: [L01-05]
project: P1
artifacts:
  - sql/scd2-customers.sql — apply changes к dim_customer
  - тест «нет наложений valid_from/to»
tags: [scd2, slowly-changing-dimensions, kimball, history]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> SCD type 2 — стандарт DWH, и **dbt snapshots делают именно это**. Чтобы в Phase 5 не «магически» работать через макросы, ты сначала пишешь SCD2 руками — так появится правильная интуиция.

## Outcomes

После урока ты:
1. Реализуешь SCD2 на чистом SQL для `dim_customer` (insert + close current + open new).
2. Различаешь, **что считать изменением** (страна — да, e-mail — спорно, last_login — нет).
3. Пишешь invariant-тесты: «нет наложений», «всегда есть current», «история непрерывна».
4. Знаешь, **когда SCD type 1 уместен** (атрибут не имеет аналитического смысла во времени).
5. Понимаешь, как dbt snapshot реализует то же самое декларативно.

## Концепт

> [!abstract] Mental model
> SCD2 = **versioned dimension**. Каждая запись = «версия атрибутов на интервал [valid_from, valid_to)». Запрос «как было на момент X» становится `WHERE X >= valid_from AND (valid_to IS NULL OR X < valid_to)`.

### Что считать изменением

Для каждого атрибута dim'а ответь:
1. **Имеет ли смысл аналитически отличать прошлое от настоящего?**
2. Если да — SCD2.
3. Если нет (last_login_ts, email — оперативный канал) — SCD1 либо вообще не в dim.

Для customer: country (да), name (да, для compliance), email (Type 1, не аналитический). Это бизнес-решение, фиксируй в ADR.

### Apply changes — алгоритм

Для каждой строки source:
1. Найти текущую (`is_current = true`) версию по natural key.
2. Если **нет** → INSERT новую как current.
3. Если есть и атрибуты SCD2 **не изменились** → ничего.
4. Если есть и **изменились** →
   - UPDATE current: `valid_to = now(), is_current = false`.
   - INSERT новую: `valid_from = now(), valid_to = NULL, is_current = true`.

В SQL это transaction.

### Invariant-тесты

```sql
-- Нет наложений valid_from/to для одного natural key.
SELECT customer_id, count(*)
FROM dim_customer
WHERE is_current = true
GROUP BY customer_id
HAVING count(*) > 1;
-- ожидание: 0 строк.

-- Всегда есть ровно одна current версия (если customer существует).
WITH cust_count AS (
    SELECT customer_id, count(*) FILTER (WHERE is_current = true) AS n
    FROM dim_customer GROUP BY customer_id
)
SELECT * FROM cust_count WHERE n != 1;
-- ожидание: 0 строк.

-- История непрерывна: valid_to(prev) = valid_from(next).
WITH chained AS (
    SELECT customer_id, valid_from, valid_to,
           lead(valid_from) OVER (PARTITION BY customer_id ORDER BY valid_from) AS next_from
    FROM dim_customer
)
SELECT * FROM chained
WHERE valid_to IS NOT NULL AND valid_to != next_from;
-- ожидание: 0 строк.
```

Эти 3 теста — invariant'ы dim_customer. Без них SCD2 — мина замедленного действия.

### Как делает dbt snapshot

```yaml
{% snapshot dim_customer_snapshot %}
{{
    config(
      target_schema='snapshots',
      unique_key='customer_id',
      strategy='check',
      check_cols=['country', 'first_name', 'last_name'],
    )
}}
SELECT * FROM {{ source('app', 'customers') }}
{% endsnapshot %}
```

dbt **сам** делает то, что ты будешь писать руками: `valid_from`, `valid_to`, `is_current`. После этого урока ты понимаешь, **что** именно делает макрос.

## Шаги

1. Прогон `templates/01-init-dim.sql` — заполняет dim_customer на момент seed.
2. Прогон `templates/02-apply-change.sql` — симулирует «клиент переехал в другую страну».
3. Прогон `templates/03-invariants.sql` — должен вернуть 0 строк во всех тестах.
4. Реши `exercises/01-merge-pattern.md` — реализация через MERGE (Postgres 15+).
5. Закоммить.

## Interactive scenario

> [!warning] Сценарий
> Аналитик: «у нас в dim_customer 50 клиентов с двумя `is_current = true`. Что делать?». Что произошло, как чинить?

> [!success]- Разбор
> Произошёл сбой apply-логики (concurrent runs / частичная транзакция / source duplicate). План:
> 1. **Не паниковать**, dim'ы изолированы от факт-таблиц по surrogate.
> 2. Найти затронутых через invariant-тест.
> 3. Для каждого: оставить current с самой свежей `valid_from`, остальные → `is_current = false`, `valid_to = current.valid_from`.
> 4. Проверить fct: возможно, кто-то JOIN'ил без `is_current` фильтра — увидел дубли.
> 5. Добавить unique constraint `WHERE is_current = true` (Postgres partial unique).

## AI prompts

> [!example] Generate apply SQL
> «Опиши таблицу `dim_customer` со схемой [...]. Сгенерируй SQL для apply changes по SCD type 2: detect changes, close current, open new. В одной транзакции.»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]].

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
sql/scd2-customers.sql
sql/scd2-invariant-tests.sql
docs/decisions/0005-scd2-policy.md
```

## Exit criteria

- [ ] Реализовал apply-логику без подсматривания.
- [ ] 3 invariant-теста зелёные.
- [ ] Знаешь, когда SCD1 уместен.

## Spaced repetition

- **D1:** примени SCD2 для dim_store (тот же паттерн).
- **D7:** реши mock-кейс «начисли SCD2 на 100M-строк за приемлемое время» — план оптимизации.
- **D30:** объясни на собеседовании за 90 секунд + дай SQL apply-логики.
