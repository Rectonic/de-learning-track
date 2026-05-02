# External repos — L01-08

## Index audit и observability

1. **[NikolayS/postgres_dba](https://github.com/NikolayS/postgres_dba)** — набор интерактивных меню для DBA. Включает диагностику unused indexes, bloat, missing FK indexes.
2. **[lesovsky/pgcenter](https://github.com/lesovsky/pgcenter)** — top-like утилита для Postgres. Видно `idx_scan / seq_scan` ratio в реальном времени.

## Index repack и maintenance

3. **[reorg/pg_repack](https://github.com/reorg/pg_repack)** — production-grade инструмент для перестройки таблиц и индексов без долгого lock'а. Альтернатива `VACUUM FULL`.

## Reference patterns

4. **[anarazel/postgres — index methods README](https://github.com/postgres/postgres/tree/master/src/backend/access)** — исходники + READMEs по btree, GIN, GiST, BRIN. Самый авторитетный референс.
5. **[citusdata/citus](https://github.com/citusdata/citus)** — distributed Postgres. Их codebase отлично показывает, как решения по индексам каскадируют на distributed planner.

## Дополнительное чтение (не репо)

- [Use the Index, Luke](https://use-the-index-luke.com/) — глава про composite колонки и leftmost prefix.
- [PostgreSQL docs § Indexes](https://www.postgresql.org/docs/current/indexes.html) — главы 11.1–11.11 покрывают всё нужное.
- [pg_stat_user_indexes docs](https://www.postgresql.org/docs/current/monitoring-stats.html#MONITORING-PG-STAT-USER-INDEXES-VIEW).
