# External repos — L01-07

## Чтение и анализ планов

1. **[dalibo/explain](https://github.com/dalibo/pev2)** — Postgres Explain Visualizer 2. Web UI на explain.dalibo.com и self-hosted. Цветом подсвечивает дорогие узлы.
2. **[depesz/Pg--Explain](https://gitlab.com/depesz/Pg--Explain)** — Perl-парсер EXPLAIN, движок за explain.depesz.com.

## Postgres production patterns

3. **[postgres/postgres — src/backend/optimizer](https://github.com/postgres/postgres/tree/master/src/backend/optimizer)** — исходник планировщика. Читать только конкретные функции, когда нужно понять «почему планировщик выбрал X». README в каждой папке — годное чтение.
4. **[citusdata/citus](https://github.com/citusdata/citus)** — distributed Postgres. Их issues и PR отлично показывают, как продвинутые DBE думают о планах.

## Performance investigation toolkit

5. **[anarazel/citext](https://wiki.postgresql.org/wiki/SlowQueryQuestions)** — официальный wiki Postgres «как задать вопрос про медленный запрос». Чек-лист, что приложить (план, schema, статы).
6. **[powa-team/powa](https://github.com/powa-team/powa)** — PostgreSQL Workload Analyzer. Self-hosted dashboard поверх pg_stat_statements + pg_stat_kcache. Production-grade alternative AWS Performance Insights.

## Дополнительное чтение

- [Use the Index, Luke](https://use-the-index-luke.com/) — лучший бесплатный курс по индексам и query planning от Markus Winand. Не репо, но критический ресурс.
