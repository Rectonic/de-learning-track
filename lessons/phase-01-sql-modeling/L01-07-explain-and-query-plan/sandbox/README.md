# Sandbox — L01-07 EXPLAIN

База: `phase-00-foundation/L00-03/sandbox` (Postgres 16-alpine).

## Файлы

- `templates/01-baseline.sql` — быстрый запрос с правильным планом.
- `templates/02-slow-query.sql` — тот же бизнес-вопрос, но плохо написанный + анти-паттерны.
- `templates/03-fix.sql` — фикс с индексом и переписанным предикатом.
- `exercises/01-explain-before-after.md` — лог сравнения планов до/после.

## Запуск

```bash
make up && make seed-bench   # сидер из L00-03 + дополнительные 1M строк в orders
make psql                    # SQL-консоль
```

В psql выполняй файлы по очереди, копируй планы в `exercises/01-explain-before-after.md`.

## Tip: читаем JSON план без шума

```sql
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) <твой запрос>;
```
Скопируй вывод в [explain.dalibo.com](https://explain.dalibo.com) — получишь интерактивную визуализацию.
