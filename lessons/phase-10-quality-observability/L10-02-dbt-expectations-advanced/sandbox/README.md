# Sandbox — L10-02

## Setup

Поверх dbt project из L05-* фаз.

```bash
cp templates/packages.yml dbt_project/
cd dbt_project
dbt deps
```

## Применение

```bash
# Custom generic test
mkdir -p tests/generic
cp ../templates/positive_amount.sql tests/generic/

# Singular test
cp ../templates/revenue_balance.sql tests/

# Schema yml для fct_orders
cp ../templates/fct_orders.yml models/marts/
```

## Запуск

```bash
dbt run -s fct_orders
dbt test -s fct_orders
```

При первом запуске проверь output:
- Сколько tests passed/failed?
- Где severity warn vs error?

## Investigation через store_failures

```bash
# Если test упал, посмотри audit table
dbt show -s "dbt_test__audit.dbt_expectations_expect_compound_columns_to_be_unique_fct_orders_order_date__order_id" \
    --limit 100
```

Или напрямую в БД:
```sql
SELECT * FROM dbt_test__audit.<long_test_name> LIMIT 100;
```

## Acceptance

- [ ] `dbt deps` устанавливает dbt_expectations.
- [ ] `dbt test -s fct_orders` отрабатывает все 10+ tests.
- [ ] Хотя бы 2 теста имеют `store_failures: true`.
- [ ] Custom generic test `positive_amount` работает.
- [ ] Singular test `revenue_balance` работает.
- [ ] Severity error vs warn различимы в output.
- [ ] Понимаешь, как `store_failures` помогает в инвестигации.
