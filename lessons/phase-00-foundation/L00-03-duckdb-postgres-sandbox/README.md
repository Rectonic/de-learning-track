---
lesson_code: L00-03
phase: 0
order: 3
title: DuckDB и Postgres локально как песочница
duration_hours: 2
prerequisites: [L00-01, L00-02]
project: P0
artifacts:
  - docker-compose.yml с postgres:16-alpine
  - sql/00_schema.sql + sql/10_seed.sql для Retail 360
  - duckdb-сессия читает Parquet из MinIO без сервера
  - Makefile: make up / psql / duck / down
tags: [duckdb, postgres, sql, sandbox, retail-360]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> SQL — главный язык DE. Чтобы практиковаться в Phase 01 не теоретически, нужен **локальный двухмоторный движок:** Postgres для OLTP/строкового, DuckDB для OLAP/колонкового. Бесплатно, на ноутбуке, без облака.

## Outcomes

После урока ты:
1. Поднимаешь Postgres 16 одной командой `make up` и подключаешься через `psql`.
2. Используешь DuckDB CLI как «локальную Athena» — читаешь Parquet прямо с диска и из MinIO.
3. Понимаешь, **когда брать строковую БД, а когда колонковую** (transactional vs analytical).
4. Загружаешь Retail 360 семпл (50k customers, 1M orders) в обе базы одной командой.
5. Делаешь первый осмысленный SQL-запрос: «топ-10 SKU по revenue за месяц» в обеих БД и сравниваешь время.

## Prerequisites

- [[L00-01-git-as-engineering-tool]] — репо с Makefile и .env.
- [[L00-02-python-env-and-pytest]] — Python ≥3.11, uv установлен.
- Docker Desktop запущен.

## Map к каркасу

- [[01_COURSE_MAP]] → Phase 0, неделя 1.
- [[02_PROJECT_CATALOG]] → P0 Engineering baseline.
- [[03_REINFORCEMENT_SYSTEM]] → recall-карточки на ACID/MVCC; application-карточки на DuckDB read_parquet.

## Концепт

> [!abstract] Mental model
> **Postgres** — это «бухгалтерский журнал»: вставки, апдейты, транзакции, индексы по строкам. Оптимизирован для записи маленьких порций и точечных чтений.
> **DuckDB** — это «Excel на стероидах для аналитика»: колонковое хранение, vectorized execution, читает Parquet/CSV/Arrow без ETL. In-process — нет сервера.

### Почему именно эти два

| Характеристика | Postgres 16 | DuckDB 0.10+ |
|---|---|---|
| Назначение | OLTP, источник правды | OLAP, ad-hoc анализ |
| Хранение | row-based | columnar |
| Развёртывание | server (контейнер/VM) | embedded (один бинарник) |
| Идеален для | приложение пишет события | аналитик читает 100M строк |
| Слабое место | агрегаты по 100M строк медленные | concurrent writes — нет |
| Стоимость | контейнер 200 MB RAM | 30 MB RAM, нет процесса |

В Phase 01–04 ты будешь грузить **сырые данные в Postgres** (как реальный OLTP-источник) и **зеркалить их в Parquet/MinIO для DuckDB** (как симуляция data lake → Athena). Это упрощённая модель того, что в проде делают через CDC + S3.

### ACID и MVCC за 60 секунд

- **Atomicity:** транзакция или вся, или никакая.
- **Consistency:** проверки и FK не нарушены до и после.
- **Isolation:** параллельные транзакции не «видят» промежуточное состояние друг друга. Postgres использует **MVCC** — каждая строка имеет версии, читатели не блокируют писателей.
- **Durability:** после COMMIT данные на диске.
- DuckDB тоже ACID, но в одном процессе. В DE-практике это значит: можно загрузить 10M строк в DuckDB-файл, сделать `BEGIN; ...; COMMIT;` и не бояться частичной записи.

### Когда брать что

> [!tip] Эвристика
> - **OLTP-симуляция** (то, что было бы в проде Postgres/MySQL) → песочница Postgres контейнер.
> - **Бронзовый/серебряный слой** (Parquet на S3) → DuckDB читает напрямую.
> - **Тесты SQL-логики** в CI → DuckDB (поднимается за миллисекунды).
> - **dbt в Phase 05** будет работать против обоих профилей.

## Шаги

1. **Перейди в sandbox:**
   ```bash
   cd lessons/phase-00-foundation/L00-03-duckdb-postgres-sandbox/sandbox
   cp .env.example .env
   ```
2. **Подними Postgres:**
   ```bash
   make up
   ```
   Compose поднимет `postgres:16-alpine` на порту 5432, healthcheck проверит готовность.
3. **Залей schema + seed:**
   ```bash
   make seed
   ```
   Создастся БД `retail360`, схема `public`, и зальются 5 таблиц с 1k тестовых строк (быстрая версия, для полной 1M используй `make seed-full`).
4. **Подключись к Postgres:**
   ```bash
   make psql
   ```
   Внутри: `\dt` (список таблиц), `SELECT count(*) FROM orders;`.
5. **Установи DuckDB CLI** (если ещё нет):
   ```bash
   # macOS
   brew install duckdb
   # или universal:
   curl https://install.duckdb.org | sh
   ```
6. **Запусти DuckDB-сессию:**
   ```bash
   make duck
   ```
   Внутри:
   ```sql
   .open retail360.duckdb
   CREATE TABLE orders AS SELECT * FROM read_parquet('data/orders/*.parquet');
   SELECT date_trunc('month', order_ts) AS month, sum(amount_cents)/100.0 AS revenue
   FROM orders GROUP BY 1 ORDER BY 1;
   ```
7. **Сравни время** одного и того же запроса в Postgres vs DuckDB на 1M строк (см. `exercises/01-bench.md`).
8. **Закоммить артефакты:**
   ```bash
   git add docker-compose.yml sql/ Makefile
   git commit -m "feat(sandbox): add postgres + duckdb local environment"
   ```

## Interactive scenario

> [!warning] Сценарий: «Аналитик жалуется, что отчёт по месячной выручке грузится 8 минут»
> Postgres-таблица `orders` (1.2M строк, 18 колонок), запрос с GROUP BY по `date_trunc('month', order_ts)` без индексов. Аналитик гоняет его 50 раз в день и хочет «ускорить».
>
> Какие три варианта ты предложишь, и в каком порядке?

> [!success]- Разбор
> 1. **Сначала пойми, нужно ли это вообще делать в OLTP.** Если запрос аналитический и тяжёлый — место не в Postgres. Перенеси в DuckDB/Parquet ежесуточный срез: `COPY (SELECT ... ) TO 's3://...' (FORMAT PARQUET)`. Аналитик гоняет в DuckDB → 200 мс.
> 2. **Если всё же оставлять в Postgres** — добавь покрывающий индекс или materialized view с auto-refresh раз в час. НЕ строй индексы под каждый ad-hoc запрос — это race к деградации записи.
> 3. **Антипаттерн:** добавлять индекс по `(date_trunc('month', order_ts))` без подумать. Лучше — partial / expression-based, либо честно вынести в OLAP-движок.
> Главный урок: «медленный SQL» — не всегда повод тюнить SQL. Иногда — повод сменить движок.

## AI prompts

> [!example] Socratic check
> «Я выполнил `SELECT count(*) FROM orders;` в Postgres за 40 ms, а тот же запрос в DuckDB на Parquet за 15 ms. Объясни мне через цепочку из 4 вопросов, **почему** при том же объёме данных DuckDB быстрее. Не давай ответ — задавай вопросы и подсказывай, когда я застряну.»

> [!example] Senior code review
> «Вот мой docker-compose.yml для локальной Postgres. Проведи review с позиции senior data engineer: какие production-привычки я уже заложил, какие важные пропустил (healthcheck, persistent volume, password rotation, статистика), что в конкретно этой версии compose-spec может сломаться. Структура: Что хорошо / Что критично / Что nice-to-have.»

## Quiz

См. [[quiz|quiz.md]] (10 вопросов, callout-формат, не требует плагина). После ответов перенеси ошибки в `anki.csv` и `80_Gap Log`.

## Anki

См. [[anki|anki.csv]]. Deck: `DE::Phase00::Sandbox`. 8 карточек: ACID/MVCC (recall × 2), Postgres vs DuckDB (discrimination × 2), DuckDB read_parquet (application × 2), failure-modes (× 2).

## External repos

См. [[external-repos|external-repos.md]] — 3 репо: jaffle_shop_duckdb, postgres-tutorial, awesome-postgres.

## Project artifact

В `retail-360-data-platform/` появляется:
```
infra/local/docker-compose.yml      # postgres сервис
infra/local/sql/00_schema.sql       # DDL Retail 360
infra/local/sql/10_seed.sql         # 1k seed
infra/local/sql/20_indexes.sql      # пустой пока — индексы в L01-08
infra/local/Makefile                # up/down/psql/duck targets
docs/decisions/0002-postgres-and-duckdb.md   # ADR-0002
```

## Exit criteria

- [ ] `make up && make seed && make psql` доходит до `\dt` и видишь 5 таблиц.
- [ ] `make duck` запускается, `read_parquet('data/orders/*.parquet')` отдаёт rows.
- [ ] Понимаешь, чем отличается ответ на «зачем Postgres» от «зачем DuckDB» — можешь сказать без подсказок.
- [ ] Коммит `feat(sandbox): add postgres + duckdb local environment` есть в истории.
- [ ] ADR-0002 описывает, почему **обе** БД, а не одна.

## Spaced repetition

- **D1:** перезапусти sandbox с нуля (`make clean && make up && make seed`) — должно работать.
- **D7:** напиши на чистом листе таблицу «Postgres vs DuckDB» по 5 признакам без подсматривания.
- **D30:** объясни ACID коллеге за 90 секунд, без слайдов. Запиши на телефон, прослушай — где буксуешь, туда новая Anki-карточка.
