---
lesson_code: L02-10
phase: 2
order: 10
title: Synthetic data generator (Retail 360)
duration_hours: 2
prerequisites: [L02-08]
project: P2
artifacts: [generate_retail360.py, seed datasets 100k rows]
tags: [python, synthetic-data, faker, seed, retail360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Без данных — нет sandbox. Нет sandbox — нет тестов и dbt-моделей. Faker и mimesis генерируют правдоподобные данные на любую таблицу: customers с фамилиями, orders с распределением по дням, products со SKU. Этот урок собирает Retail 360 датасет (customers + products + stores + orders + order_items) на 100k строк, который мы будем использовать **до конца курса**.

## Outcomes
- Генерируешь правдоподобный Retail 360 dataset через `faker`.
- Контролируешь `seed` для reproducibility (тот же seed = тот же data).
- Соблюдаешь referential integrity: `order.customer_id` ∈ `customers.id`.
- Распределение времени: smooth daily traffic, с peak вечером.
- Сохраняешь как Parquet с partitioning by `order_date`.

## Prerequisites
- [[L02-08-cli-typer|L02-08]].
- [[L02-07-csv-parquet-pyarrow|L02-07]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 2.
- [[02_PROJECT_CATALOG]] — этот dataset питает все sandbox начиная с Phase 4.

## Концепт

> [!abstract] Mental model
> Synthetic data — это **тестовый dataset, который выглядит как production**. Цель: даёт тебе возможность писать pipeline без реальных PII, а также воспроизводимо проверять корнер-кейсы (seed=42 даёт ту же кривую распределения каждый раз).

### Retail 360 schema

```
dim_customer    (50 000)   id, email, full_name, country, created_at
dim_product     (5 000)    sku, name, category, price_cents
dim_store       (50)       store_id, region, country
fct_orders      (300 000)  order_id, customer_id, store_id, ordered_at, status, amount_cents
fct_order_items (~900 000) order_id, sku, qty, line_amount_cents
```

### Распределения

- **customers**: Pareto по `country` (US 50%, EU 30%, остальные 20%).
- **orders**: per-day count = N + sin(weekday) + sin(hour). Покрытие 365 дней.
- **basket size**: lognormal mean=3, max=20.
- **status**: 80% paid, 12% pending, 5% cancelled, 3% refunded.
- **price drift**: ±5% от base за период (не строго постоянная цена).

### Referential integrity

Сначала генерируешь dimensions, потом facts с FK из них:
```python
customers = generate_customers(50_000)
customer_ids = [c["id"] for c in customers]
orders = [generate_order(rng.choice(customer_ids)) for _ in range(300_000)]
```

### Reproducibility

```python
import random
import numpy as np
from faker import Faker
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
fake = Faker()
Faker.seed(SEED)
```

Один SEED фиксирует **всё**.

## Шаги
1. `templates/generate_retail360.py` — функции для каждой таблицы + main entry.
2. CLI: `python -m generate_retail360 --rows 1000 --out data/seed/`.
3. Проверь outputs: `customers.parquet`, `products.parquet`, `orders/order_date=2026-04-28/part.parquet`.
4. Quick sanity: `duckdb -c "select count(*), min(ordered_at), max(ordered_at) from 'orders/**/*.parquet'"`.

## Interactive scenario

> [!warning] Scenario
> Партнёр клонирует репо, запускает `python generate_retail360.py --seed 42 --rows 1000`. У тебя файл `customers.parquet` отличается от его. Что не так?

> [!success]- Разбор
> Где-то остался implicit randomness. Faker.seed() не покрывает `random.choices`/`numpy`/`uuid.uuid4` отдельно. Решение: фиксировать `random.seed`, `np.random.seed`, `Faker.seed`. Не использовать `uuid.uuid4()` для синтетики (используй `uuid.UUID(int=rng.getrandbits(128))`).

## AI prompts

> [!example] Distribution sketch
> «Я генерирую orders с timestamp. Хочу: weekend 30% меньше, hour-of-day с пиком 19:00 (gauss σ=3h). Напиши функцию `pick_timestamp(date, rng) -> datetime` без зависимостей кроме random.»

## Quiz
[[L02-10-synthetic-data-generator/quiz|Quiz: 6 вопросов]]

## Anki
[[L02-10-synthetic-data-generator/anki.csv|anki.csv]]

## External repos
[[L02-10-synthetic-data-generator/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/data/seed/`: 5 parquet файлов/директорий, ~100MB total, генерируется `make seed`. Используется как fixture для всех downstream уроков.

## Exit criteria
- [ ] `python -m generate_retail360 --seed 42` дважды → одинаковые файлы (sha256).
- [ ] Referential integrity 100% (нет orphan FK).
- [ ] Orders покрывают 365 дней с распределением.
- [ ] Total rows = customers 50k + products 5k + orders 300k + order_items ~900k.

## Spaced repetition
- D1: где живёт seed.
- D7: distribution для timestamps.
- D30: на новом sandbox — `make seed` работает чисто?
