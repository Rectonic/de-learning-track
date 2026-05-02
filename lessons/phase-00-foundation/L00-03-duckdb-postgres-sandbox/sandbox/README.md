# Sandbox — L00-03

## Запуск за 1 команду

```bash
cp .env.example .env
make up && make seed && make psql
```

## Targets

| Команда | Что делает |
|---|---|
| `make up` | Поднимает postgres:16-alpine на :5432 с healthcheck |
| `make down` | Останавливает контейнер, **сохраняет volume** |
| `make clean` | Удаляет контейнер И volume (полная очистка) |
| `make seed` | Загружает schema + 1k seed (быстро) |
| `make seed-full` | Генерит и загружает 1M orders через `_shared/sample-data-generators` |
| `make psql` | Открывает psql внутри контейнера |
| `make duck` | Запускает duckdb CLI с предзагруженным `retail360.duckdb` |
| `make bench` | Прогон bench-запроса в Postgres и DuckDB, сравнение времени |

## Что внутри

- `docker-compose.yml` — postgres сервис с named volume `pgdata-l00-03`.
- `.env.example` — POSTGRES_USER/DB/PASSWORD, не коммить `.env`.
- `sql/00_schema.sql` — DDL Retail 360: customers, products, stores, orders, order_items.
- `sql/10_seed.sql` — INSERT 1k тестовых строк.
- `data/orders/` — 1k Parquet-файлов для DuckDB-сессии (генерится при первом `make seed`).
- `Makefile` — все targets выше.
- `exercises/01-bench.md` — упражнение «сравни Postgres vs DuckDB на одном и том же запросе».
- `exercises/02-attach-postgres-from-duckdb.md` — упражнение через postgres_scanner.

## Cleanup

Перед закрытием ноутбука: `make down` (контейнер вниз, данные на месте). Перед сменой ветки: `make clean`.
