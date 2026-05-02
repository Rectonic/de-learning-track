SHELL := /bin/bash
COMPOSE := docker compose
SERVICE := postgres
DUCKDB_FILE := retail360.duckdb

.PHONY: up down clean seed seed-full psql duck bench logs ps

up:
	$(COMPOSE) up -d
	@echo "Waiting for postgres healthcheck..."
	@until [ "$$($(COMPOSE) ps --format json $(SERVICE) | grep -o '"Health":"healthy"')" ]; do sleep 1; done
	@echo "Postgres ready on :$${POSTGRES_PORT:-5432}"

down:
	$(COMPOSE) down

clean:
	$(COMPOSE) down -v
	rm -f $(DUCKDB_FILE)
	rm -rf data/orders

seed:
	@echo "Schema + seed уже накатились через /docker-entrypoint-initdb.d"
	@$(COMPOSE) exec -T $(SERVICE) psql -U $${POSTGRES_USER:-retail360} -d $${POSTGRES_DB:-retail360} -c '\dt'

seed-full:
	@echo "Generating 1M orders into data/ ..."
	cd ../../../../_shared/sample-data-generators && \
		uv run python generate_retail360.py --rows-multiplier 1.0 --output ../../lessons/phase-00-foundation/L00-03-duckdb-postgres-sandbox/sandbox/data --seed 42
	@echo "Loading orders into postgres..."
	$(COMPOSE) exec -T $(SERVICE) psql -U $${POSTGRES_USER:-retail360} -d $${POSTGRES_DB:-retail360} -c "TRUNCATE orders, order_items CASCADE;"
	$(COMPOSE) exec -T $(SERVICE) psql -U $${POSTGRES_USER:-retail360} -d $${POSTGRES_DB:-retail360} -c "\\copy orders FROM '/data/orders.csv' CSV HEADER" || true

psql:
	$(COMPOSE) exec $(SERVICE) psql -U $${POSTGRES_USER:-retail360} -d $${POSTGRES_DB:-retail360}

duck:
	@command -v duckdb >/dev/null || (echo "Install duckdb: brew install duckdb"; exit 1)
	duckdb $(DUCKDB_FILE) -init duckdb-init.sql

bench:
	@echo "=== Postgres ==="
	@$(COMPOSE) exec -T $(SERVICE) psql -U $${POSTGRES_USER:-retail360} -d $${POSTGRES_DB:-retail360} -c "\timing on" -c "SELECT date_trunc('month', order_ts) AS m, sum(amount_cents)/100.0 AS rev FROM orders GROUP BY 1 ORDER BY 1;"
	@echo "=== DuckDB ==="
	@duckdb $(DUCKDB_FILE) -c ".timer on" -c "SELECT date_trunc('month', order_ts) AS m, sum(amount_cents)/100.0 AS rev FROM read_parquet('data/orders/*.parquet') GROUP BY 1 ORDER BY 1;"

logs:
	$(COMPOSE) logs -f $(SERVICE)

ps:
	$(COMPOSE) ps
