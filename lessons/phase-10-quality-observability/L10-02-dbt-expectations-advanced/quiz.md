---
quiz_for: L10-02
---

# Quiz — L10-02

> [!question] 1. Чем `dbt_expectations` отличается от dbt schema tests?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Schema tests (NOT NULL, unique, accepted_values, relationships) — basic. dbt-expectations — 60+ tests из Great Expectations: distribution (mean/stdev), regex, recent_data, compound unique, custom. Покрывает все 6 dimensions из L10-01.

> [!question] 2. Что делает `store_failures: true`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Сохраняет failing rows в audit table в schema `dbt_test__audit.<test_name>`. Без неё видишь только «N rows failed». С ней — SELECT * by failing rows для root-cause investigation. Game-changer для on-call.

> [!question] 3. severity error vs warn — exit code и эффект на CI.
> Confidence: ___/5
>
> > [!success]- Ответ
> > **error** (default) — exit 1, ломает CI/Airflow task. **warn** — exit 0, печатает в отчёт. Используй warn для начинающих metrics или когда threshold не финализирован. Tier 1 → error, Tier 2/3 + experimental → warn.

> [!question] 4. `warn_if: ">10"`, `error_if: ">100"` — что значит?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Conditional severity: если failing rows > 10 → warn, > 100 → error. Полезно для распределённых проблем: 5 rows badly = warning «aware», 200 rows badly = error «реакция нужна». Без conditional — даже 1 row error.

> [!question] 5. Чем generic test отличается от singular test?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **Generic** — переиспользуемый, parametrized (`{% test name(model, column_name) %}`), вызывается из YAML. Файл в `tests/generic/`. **Singular** — одноразовый SQL для конкретной проверки (e.g. revenue balance), файл в `tests/`. Для cross-model checks → singular.

> [!question] 6. Tier 1 model `fct_orders`. test mean amount валится. Почему НЕ выключать тест?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Тест работает правильно — данные изменились. Выключение = слепое пятно. Правильно: 1) понять root cause через `store_failures`, 2) если data — fix upstream; если business изменения (promo) — обновить bounds с комментарием; 3) если slow drift — обсудить с stakeholder и обновить SLO.
