---
lesson_code: L02-06
phase: 2
order: 6
title: Bad records и quarantine
duration_hours: 2
prerequisites: [L02-05]
project: P2
artifacts: [validate.py, quarantine/, validation_report.json]
tags: [python, validation, quarantine, data-quality, pydantic]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Реальные данные грязные: пропущенные поля, кривые типы, ID-шники, которых нет в reference data. Если pipeline падает на первой плохой строке — теряешь ночь. Если он молча скипает — теряешь данные. Правильный pattern: **quarantine** — bad записи едут в отдельный корзину с причиной, pipeline продолжает, отчёт показывает, сколько ушло в карантин.

## Outcomes
- Различаешь fail-fast (ConfigError) от skip-and-quarantine (DataValidationError).
- Пишешь валидаторы на pydantic v2 для row-level схемы.
- Реализуешь паттерн quarantine: одна good-партиция + одна bad-партиция с reason.
- Считаешь validation rate и sets threshold (% bad → alert/abort).
- Понимаешь, почему quarantine лучше try/except вокруг каждой строки.

## Prerequisites
- [[L02-05-tests-unit-integration-fixtures|L02-05]].
- [[L02-04-structured-exceptions-retry-policy|L02-04]] — `DataValidationError` определён.

## Map к каркасу
- [[01_COURSE_MAP]] Phase 2.
- [[03_REINFORCEMENT_SYSTEM]].

## Концепт

> [!abstract] Mental model
> Pipeline = функция `(input rows) → (good rows, bad rows, report)`. **Никогда** не teряй bad rows — они нужны для debugging и retry-я. **Никогда** не пускай их в downstream — они ломают аналитику. Quarantine — это namespace для отверженных строк с метаданными почему.

### Anatomy of quarantine

```
data/
  bronze/
    orders/
      load_date=2026-04-28/
        good/        ← валидные строки → idет в silver
          part-0001.parquet
        quarantine/  ← плохие + reason
          part-0001.jsonl     # row + error in one file для debugging
        _validation.json      # report: {total, good, bad, reasons: {...}}
```

### Уровни валидации

1. **Schema** (pydantic / pyarrow schema): типы, required поля.
2. **Domain** (custom): `amount_cents >= 0`, `status in ('pending','paid','cancelled')`.
3. **Referential** (later in silver): `customer_id` существует в `dim_customer`.
4. **Business** (later in gold): `paid_at >= ordered_at`.

В bronze — только 1 и 2 (быстро, локально по строке). 3 и 4 в SQL/dbt-тестах.

### Pydantic v2

```python
class OrderRow(BaseModel):
    order_id: str = Field(min_length=1)
    customer_id: str
    amount_cents: int = Field(ge=0)
    ordered_at: datetime
    status: Literal["pending", "paid", "cancelled"]
```

`OrderRow.model_validate(raw_dict)` либо возвращает model, либо raise `ValidationError` с подробной location.

### Threshold pattern

Не каждый bad record — авария. Но >5% — уже сигнал. Pipeline считает rate и:
- < threshold (e.g., 1%): просто quarantine.
- >= threshold: quarantine + WARN log + alert.
- > kill threshold (e.g., 20%): abort run, что-то на стороне источника пошло сильно не так.

## Шаги
1. `templates/validate.py` — `validate_rows(rows, schema)` → `(good, bad)`.
2. `templates/quarantine.py` — `write_quarantine_partition(bad, dst_dir)`.
3. `templates/test_validate.py` — кейсы: все good, mix, all bad.
4. Прогнать на seed-датасете и посмотреть `_validation.json`.

## Interactive scenario

> [!warning] Scenario
> Pipeline идёт хорошо 3 недели, потом за один прогон 40% строк уехало в quarantine с reason `customer_id: field required`. Что делать?

> [!success]- Разбор
> Контракт сломан со стороны API: либо новая версия удалила поле, либо назвала иначе (`customerId` вместо `customer_id`). Hit threshold → pipeline должен был abort-нуться. Действия: (1) проверь quarantine — какая структура у первой bad row; (2) залезь в API changelog; (3) если вендор переименовал — патч validator или translation layer; (4) backfill пропущенный день после фикса.

## AI prompts

> [!example] Schema generation
> «Вот 10 строк из API в JSON. Сгенерируй pydantic v2 модель с правильными типами и Field constraints. Поля, у которых nullability неоднозначна — пометь в комментарии для проверки.»

## Quiz
[[L02-06-bad-records-quarantine/quiz|Quiz: 7 вопросов]]

## Anki
[[L02-06-bad-records-quarantine/anki.csv|anki.csv]]

## External repos
[[L02-06-bad-records-quarantine/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/src/retail360/validation/`: `schemas.py` (pydantic models), `validator.py` (validate + quarantine), и `quarantine/` partition в bronze.

## Exit criteria
- [ ] Pydantic схемы для orders/customers/products.
- [ ] `validate.py` возвращает `(good, bad)` без exceptions для bad строк.
- [ ] Quarantine партиция с JSONL + reason.
- [ ] `_validation.json` отчёт с counts.
- [ ] Threshold pattern с alert/abort.

## Spaced repetition
- D1: схема quarantine партиции.
- D7: 4 уровня валидации — где какой.
- D30: на ревью — где try/except вокруг строки.
