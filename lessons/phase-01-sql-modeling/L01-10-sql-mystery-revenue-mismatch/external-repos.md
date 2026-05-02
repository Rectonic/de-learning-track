# External repos — L01-10

## Reconciliation patterns

1. **[great-expectations/great_expectations](https://github.com/great-expectations/great_expectations)** — фреймворк проверок, включает recipes для cross-table reconciliation. Полезно для шага «test added» в incident report.

2. **[montecarlodata/data-quality-incident-postmortems](https://github.com/montecarlodata)** — Monte Carlo blogposts (через сайт) с реальными разборами data downtime. Прокачка интуиции.

## Metric layers и contracts

3. **[cube-js/cube](https://github.com/cube-js/cube)** — open-source semantic layer. Их docs показывают, как metrics декларируются единожды и потом потребляются BI/API — это то, к чему стоит стремиться, чтобы избежать «status semantics drift».

4. **[transform-data/metricflow](https://github.com/dbt-labs/metricflow)** — dbt MetricFlow. Тоже метрика как contract, но в экосистеме dbt.

## Incident response

5. **[google/sre-book — postmortem culture chapter](https://sre.google/sre-book/postmortem-culture/)** — не репо, но обязательный референс по структуре incident report и blameless culture.

## Дополнительное чтение

- [Locally Optimistic blog — «Why is this number this number»](https://locallyoptimistic.com/) — целая серия про методологию reconciliation.
