# Sandbox — L01-01

## Использовать с базой Retail 360 из L00-03

```bash
cd ../../phase-00-foundation/L00-03-duckdb-postgres-sandbox/sandbox
make up && make seed
cd -
```

## Файлы

- `templates/before.sql` — стартовый уродливый nested-запрос.
- `templates/after.sql` — эталонная CTE-форма.
- `exercises/01-top-skus-by-country.md` — Retail 360 запрос с нуля.
- `exercises/02-rewrite-real-sql.md` — упражнение «найди в интернете и перепиши».

## Запустить

```bash
psql -h localhost -U retail360 -d retail360 -f templates/before.sql
psql -h localhost -U retail360 -d retail360 -f templates/after.sql
```
