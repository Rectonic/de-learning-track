---
lesson_code: L02-09
phase: 2
order: 9
title: Schema drift detection
duration_hours: 2
prerequisites: [L02-06]
project: P2
artifacts: [schema_diff.py, expected_schema.json]
tags: [python, schema-drift, contracts, observability]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Источник данных однажды добавит/удалит/переименует колонку — и сделает это **молча**. Если pipeline не следит за схемой, он либо роняет downstream через 3 часа, либо пишет правильный вид но неправильные данные (новая колонка `total_with_tax` называется как старая `total`). Schema drift detection — это контракт между источником и pipeline: «вот что я ожидаю, отклонения сообщаются».

## Outcomes
- Снимаешь актуальную схему из batch (orders sample) и сравниваешь с `expected_schema.json`.
- Различаешь breaking (removed/renamed/type change) от non-breaking (added optional, widened type).
- Реализуешь auto-allow non-breaking + alert on breaking.
- Версионируешь expected schema в репо — schema-as-code.
- Знаешь, когда blocking (abort run) vs non-blocking (warn).

## Prerequisites
- [[L02-06-bad-records-quarantine|L02-06]].
- [[L02-07-csv-parquet-pyarrow|L02-07]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 2.
- [[03_REINFORCEMENT_SYSTEM]].

## Концепт

> [!abstract] Mental model
> Pipeline ↔ источник = контракт по схеме. Контракт нарушается тихо. Detection превращает молчаливое нарушение в **сигнал**: log/alert/abort. Схема — артефакт в git, не в голове.

### Категории drift

| Тип | Пример | Severity |
|---|---|---|
| Field added (optional) | `+ shipping_method: string?` | INFO |
| Field added (required, has default) | `+ region: string = 'unknown'` | INFO |
| Field removed | `- promo_code` | BREAKING |
| Field renamed | `customer_id → customerId` | BREAKING (de facto removed + added) |
| Type narrowed | `int64 → int32` | BREAKING |
| Type widened | `int32 → int64` | INFO |
| Required → optional | `customer_id required → optional` | WARN |
| Optional → required | `coupon optional → required` | BREAKING |
| Format changed | `"2026-04-28" → 1714262400` | BREAKING |

### Алгоритм

```
expected = load_schema_from_git("schemas/orders.json")
actual = derive_schema_from_sample(rows[:1000])
diff = compare(expected, actual)

if any(d.severity == "BREAKING" for d in diff):
    raise SchemaDriftError(diff)
for d in diff:
    if d.severity in {"WARN", "INFO"}:
        logger.warning("schema drift: %s", d)
```

### Что делать с breaking

1. **Abort run.** Не пиши в bronze — потом silver/gold проще починить.
2. **Quarantine batch** в специальный namespace `bronze/_drift/<table>/<run_id>/`.
3. **Alert.** Severity P1 — кто-то должен посмотреть в течение часа.
4. **Update expected schema** в git с PR-ревью. Не auto-merge.

### Schema as code

Храним `schemas/` директорию в репо:
```
schemas/
  orders.v3.json
  orders.CHANGELOG.md
  customers.v2.json
```
JSON Schema или собственный формат. Версионирование — semver: minor (added optional), major (breaking). PR с изменением схемы = communication event.

## Шаги
1. `templates/schema_diff.py` — `diff(expected, actual)` → список `Change` с severity.
2. `templates/expected_schema.json` — пример контракта для orders.
3. `templates/test_schema_diff.py` — кейсы для каждой категории drift.

## Interactive scenario

> [!warning] Scenario
> В понедельник pipeline прошёл, во вторник — упал на silver слое: `column "amount_eur" does not exist`. В bronze файлах за вторник колонка есть, но называется `amount_in_eur`. Что в pipeline стоило сделать?

> [!success]- Разбор
> Schema drift detection поймал бы переименование (`amount_eur → amount_in_eur` = removed + added) на bronze слое и aborted-нул бы run до записи. Без detection — bronze получился, но silver упал в 3 утра. Фикс: добавить detection как первый этап ingest job, expected schema в git.

## AI prompts

> [!example] Diff explanation
> «Вот expected vs actual JSON Schema. Скажи: какие изменения breaking, какие — нет. Для каждого — рекомендуй reaction (auto-merge / WARN / BLOCK). Объясни почему.»

## Quiz
[[L02-09-schema-drift-detection/quiz|Quiz: 7 вопросов]]

## Anki
[[L02-09-schema-drift-detection/anki.csv|anki.csv]]

## External repos
[[L02-09-schema-drift-detection/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/schemas/`: `orders.v1.json`, `customers.v1.json`, `CHANGELOG.md`. CLI команда `retail360 ingest --check-schema=strict|warn|skip`.

## Exit criteria
- [ ] `expected_schema.json` хранится в git, обновляется через PR.
- [ ] `schema_diff.py` возвращает список `Change` с severity.
- [ ] BREAKING change блокирует run.
- [ ] Тесты для каждой категории drift.

## Spaced repetition
- D1: что breaking, что нет.
- D7: версионирование expected schema.
- D30: на ревью PR на схему — есть changelog?
