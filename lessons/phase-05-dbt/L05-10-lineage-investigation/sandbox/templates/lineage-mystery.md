# Lineage mystery — runbook template

> Заполняй этот шаблон каждый раз, когда расследуешь lineage-инцидент. Через 5 расследований выведешь персональный паттерн.

## 1. Симптом

- Что пользователь видит: _<например, "12% строк в Weekly Revenue имеют customer_country = NULL с понедельника">_
- Когда впервые замечено: _<дата/час>_
- Severity (P0/P1/P2/P3): _<>_

## 2. Верхняя модель / exposure

- Exposure: _<weekly_revenue_dashboard>_
- Питающая модель: _<fct_revenue>_
- Метрика/колонка: _<customer_country>_

## 3. Lineage path

```
exposure: weekly_revenue_dashboard
  └── model: fct_revenue
        ├── model: stg_orders         ← source: raw_oltp.orders
        └── model: dim_customers
              ├── model: stg_customers ← source: raw_oltp.customers
              └── seed:  country_codes
```

## 4. Column trace

| Узел | Имеет колонку? | Значение/трансформация | NULL? |
|---|---|---|---|
| source raw_oltp.customers | да (`country`) | as-is | 0% |
| stg_customers | да | `lower(country) as country_code` | 0% |
| seed country_codes | да (`country_name`) | static | 1 row NULL ⚠️ |
| dim_customers | да | `inner join country_codes` | потеряли rows |
| fct_revenue | да | `dim_customers.country_name` | 12% NULL |

## 5. Точка обрыва

- Узел: _<seed: country_codes>_
- Тип: _<missing reference data / cast / rename / join type / incremental window>_

## 6. Root cause classification

- [ ] Источник (upstream contract change)
- [ ] Staging (rename / cast / parse)
- [x] Mart (join type / grain / dedup)
- [ ] Seed (stale reference data)
- [ ] Incremental (lookback window / merge key)

## 7. Fix

- [ ] Quick: _<git revert seed commit>_
- [ ] Long: _<add not_null test on country_codes.country_name + accepted_values on stg_customers.country_code with severity warn>_
- [ ] Контракт: _<нужен ли SLA с upstream team по новым country-кодам?>_

## 8. Validation

```bash
dbt seed --select country_codes
dbt build --select +fct_revenue
dbt test --select +fct_revenue
```

Acceptance: NULL-rate в `fct_revenue.customer_country` < 0.1%.

## 9. Lessons learned

- _<что добавили в playbook>_
- _<что добавили в alerting>_
- _<что обсудить на retro>_
