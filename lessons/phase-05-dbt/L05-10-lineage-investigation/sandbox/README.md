# Sandbox — L05-10 Lineage investigation

Цель: пройти один mystery-сценарий целиком — от симптома до runbook'а.

## Шаги

1. Используй dbt-проект из [[L05-08-exposures-semantic-layer|L05-08]] (там уже есть `fct_orders`, `dim_customers`, `country_codes` seed, exposure `weekly_revenue_dashboard`).
2. **Сломай данные** — открой `seeds/country_codes.csv`, замени строку `US,United States,USD,en` на `US,,USD,en` (пустой `country_name`). Сохрани, закоммить.
3. `dbt seed --select country_codes && dbt build` — проходит, потому что в seed нет `not_null` теста.
4. `dbt docs generate && dbt docs serve` — открой DAG `fct_orders` (или mart, который джойнит к dim_customers).
5. **Открой `templates/lineage-mystery.md`** и заполняй по мере расследования.
6. Найди точку обрыва: `select * from {{ ref('country_codes') }} where country_name is null` → 1 row.
7. Зафиксируй runbook → исправь seed → `dbt build --select +fct_orders` → tests pass.

## Bonus: добавь защиту, чтобы это не повторилось

В `seeds/_seeds.yml`:

```yaml
seeds:
  - name: country_codes
    columns:
      - name: country_name
        tests:
          - not_null
```

После этого `dbt seed` падает на сломанном CSV — Mystery становится **catch-and-fail**, а не silent NULL.

## Acceptance

- [ ] Заполненный `lineage-mystery.md` с конкретными командами проверки.
- [ ] dbt-test ловит проблему до того, как она доходит до mart.
- [ ] Можешь объяснить, почему `inner join` к seed скрывает rows (vs `left join + coalesce`).
