# Sandbox — L01-08 Indexes

База: `phase-00-foundation/L00-03/sandbox`.

## Файлы

- `templates/01-experiments.sql` — 5 экспериментов: btree, composite, partial, covering, expression.
- `templates/02-find-unused.sql` — запрос к pg_stat_user_indexes для аудита.
- `exercises/01-index-decision-log.md` — ADR-шаблон для каждого индекса.

## Запуск

```bash
make up && make seed && make seed-bench
make psql
```

## Tip

Для каждого эксперимента: запусти запрос **без индекса** через `EXPLAIN ANALYZE`, потом создай индекс, снова прогон, сравни actual time и buffers. Записывай в `index-decision-log.md` — так растёт твоя интуиция, а не шпаргалка.
