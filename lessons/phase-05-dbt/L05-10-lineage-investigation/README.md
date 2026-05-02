---
lesson_code: L05-10
phase: 5
order: 10
title: Lineage investigation lab
duration_hours: 1.5
prerequisites: [L05-02]
project: P3
artifacts: [lineage-mystery.md, dbt-docs-walkthrough.md]
tags: [dbt, lineage, debugging, dag, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Когда в `gold.fct_revenue` появляется `NULL` в колонке `customer_country` — нужно за минуты пройти по lineage от метрики до источника и найти, **где** именно теряется информация. Этот урок учит читать dbt DAG как карту расследования, а не как декоративную схему.

## Outcomes

После урока ты можешь:
1. Открыть `dbt docs` и за 60 секунд найти все upstream-зависимости любой модели.
2. Использовать селекторы `+model_name+`, `@model_name`, `tag:`, `state:modified+` для точечного билда.
3. Восстановить **column-level lineage** (где конкретный столбец появляется/преобразуется/теряется) через ручной обход.
4. Определить класс инцидента (источник, staging, transformation, mart) по симптому в верхней модели.
5. Решить, что чинить first: данные (backfill), модель (логика), или контракт (схема источника).

## Prerequisites

- [[L05-02-dbt-tests-docs-freshness|L05-02]] — `dbt docs generate` и `_models.yml`.
- [[L05-03-incremental-models|L05-03]] — incremental поведение, late-arriving data.
- [[L05-08-exposures-semantic-layer|L05-08]] — exposures как нижняя точка lineage.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 5, dbt-аналитический слой.
- `02_PROJECT_CATALOG.md` → P3 (dbt warehouse), P11 (observability).
- `03_REINFORCEMENT_SYSTEM.md` → application + failure-mode карточки.

## Концепт

> [!abstract] Mental model
> dbt DAG — это направленный граф, где **каждое ребро = `ref()` или `source()`**. Lineage-investigation = обратный обход: от симптома (NULL/wrong value) вниз по графу до точки появления проблемы.

### Селекторы dbt — карманный справочник

| Селектор | Значит | Когда нужен |
|---|---|---|
| `model_name` | только эта модель | smoke-test одной модели |
| `+model_name` | модель + все её ancestors | "соберу всё, на что она опирается" |
| `model_name+` | модель + все её descendants | "что сломается, если изменю эту модель" |
| `+model_name+` | вся upstream + downstream цепочка | полное окружение модели |
| `@model_name` | то же что `+m+`, плюс ancestors descendants | максимум контекста |
| `tag:core` | по тегу | run всех "core" моделей |
| `source:raw_oltp+` | от источника вниз | backfill после refresh источника |
| `state:modified+` | изменённые + downstream | slim CI |
| `path:models/marts` | по пути | run только marts |
| `result:error+` | переcборка после ошибки | recovery |

### Алгоритм расследования (failure-mode protocol)

1. **Симптом**: пользователь жалуется → "В дашборде revenue пустые поля customer_country с понедельника".
2. **Верхняя модель**: какая модель/exposure поставляет цифру? `weekly_revenue_dashboard` → `fct_revenue` → `dim_customers`.
3. **Lineage обход**: `dbt docs` → DAG → пройти по рёбрам вниз. Записать каждый узел в чек-лист.
4. **Column trace**: в каждом узле найти `customer_country` — есть/нет/трансформация.
5. **Точка обрыва**: где `country` исчезает или становится NULL — это **горизонт инцидента**.
6. **Root cause classification**:
   - в источнике (новые `NULL` пришли) → backfill / контракт с upstream;
   - в staging (rename/cast потерял) → fix модель;
   - в mart (join потерял rows) → проверить тип join (inner vs left), grain;
   - в seed (устарел country_codes) → обновить seed.
7. **Validation**: `dbt build --select +fct_revenue` после fix → tests должны пройти.

### Что даёт `dbt docs`

`dbt docs generate` собирает `manifest.json` + `catalog.json`. `dbt docs serve` поднимает локальный сайт с DAG (визуальный граф), описаниями колонок (из doc blocks), tests, freshness, source code. Это **первое место, куда идти**, не SQL-эдитор.

## Шаги

1. **Подготовка mystery-сценария**: Используй `templates/seed_buggy_data.py` (после [[L05-07-seeds-and-reference-data|L05-07]] paradigm) — он подсунет `seeds/country_codes.csv` со сломанной строкой (US стало `null`).
2. **Build**: `dbt build` — пройдёт, но `fct_revenue.customer_country` теперь имеет 12% NULL.
3. **Открой dbt docs**: `dbt docs generate && dbt docs serve` → найди `fct_revenue` → DAG-вью.
4. **Иди по lineage вниз**: `fct_revenue` → `stg_orders` → `source: raw.orders`. Где customer_country?
5. **Column trace**: оказывается, `customer_country` берётся из join к `dim_customers`, а тот к seed `country_codes`.
6. **Найди обрыв**: `select count(*) from {{ ref('country_codes') }} where country_name is null` → 1 строка.
7. **Зафиксируй расследование**: заполни `templates/lineage-mystery.md` (см. ниже).
8. **Fix**: исправь seed → `dbt seed --select country_codes` → `dbt build --select +fct_revenue` → tests pass.

## Interactive scenario

> [!warning] Ситуация
> В понедельник после weekend-релиза дашборд "Weekly Revenue" показывает `(null)` для 12% строк в разрезе country. Это новый PR изменил `dim_customers`, или это данные? У тебя 30 минут до stand-up'а с CFO.

> [!success]- Разбор
> 1. **Не открывай SQL первой моделью** — открой dbt docs, посмотри DAG `fct_revenue`. 2. Узнай, что customer_country приходит из `dim_customers ← seed country_codes`. 3. `git log seeds/country_codes.csv` — был ли коммит на выходных? Да: переименование, `country_name` стал `country_full_name` без backfill. 4. Это **класс mart-level rename**, не источник, не staging. 5. Quick fix: `git revert` коммита seed. Long fix: добавить generic test `not_null` на `country_name` в seed schema.

> [!warning] Продвинутая ситуация
> Симптом тот же, но git-blame пуст — никаких изменений в моделях за неделю. NULL-rate растёт линейно с понедельника.

> [!success]- Разбор
> Класс **upstream data drift**. Источник стал писать новые country-коды, которых нет в seed. Источник лечить нельзя — добавь `accepted_values` test на staging с `severity: warn`, и сделай `union` неизвестных кодов в `dim_customers` со значением `Unknown`. Свяжи с upstream team — это контракт, не баг.

## AI prompts

> [!example] Socratic check
> "Ты — staff DE. У меня в `fct_revenue.customer_country` 12% NULL. Не давай решение. Задай 5 вопросов, которые сузят гипотезу до одного из: (a) источник, (b) staging cast, (c) mart join, (d) seed, (e) incremental window. Не двигайся дальше, пока я не отвечу на все 5."

> [!example] Senior code review
> "Я нашёл точку обрыва в `dim_customers.sql` строка 23 — `inner join country_codes`. Думаю заменить на `left join` + `coalesce(country_name, 'Unknown')`. Какие downstream-эффекты? Какие тесты добавить, чтобы такой инцидент алертил, а не молча сглаживался?"

## Quiz

См. [[quiz|quiz.md]] — 6 вопросов на селекторы и алгоритм расследования.

## Anki

См. [[anki|anki.csv]] — 6 карточек, deck `DE::Phase05::Lineage`.

## External repos

См. [[external-repos]].

## Project artifact

В `retail-360-data-platform` репо появляется:

```
docs/
  runbooks/lineage-mystery.md         # шаблон-протокол расследования
dbt/
  models/marts/_models.yml            # severity: warn на accepted_values для country
```

## Exit criteria

- [ ] Можешь объяснить разницу между `+m`, `m+`, `+m+`, `@m` без подсказки.
- [ ] За 5 минут проходишь mystery-сценарий: docs → lineage → column trace → fix.
- [ ] Заполнил `lineage-mystery.md` с конкретными SQL-командами проверки.
- [ ] Знаешь, когда лечить **код**, когда **данные**, когда **контракт с upstream**.

## Spaced repetition

- D1: повторить таблицу селекторов на bash-карточках.
- D7: симулировать второй mystery-сценарий (NULL в другой модели), пройти алгоритм.
- D30: перепрочитать `lineage-mystery.md` собственный — есть ли паттерны для playbook'а observability?
