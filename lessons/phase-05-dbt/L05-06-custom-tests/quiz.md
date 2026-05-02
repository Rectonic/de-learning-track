# Quiz — L05-06 Custom tests

> Confidence до: __ / 5

> [!question] 1. Singular vs generic test?
> [!success]- Ответ
> Singular: `.sql` файл в `tests/`, одноразовый business invariant. Generic: parameterized macro в `tests/generic/` — re-usable, declared в schema.yml.

> [!question] 2. Test passes когда?
> [!success]- Ответ
> SELECT возвращает 0 rows. dbt оборачивает test в `SELECT * FROM (...)` и считает count(*). Empty = pass.

> [!question] 3. severity варианты?
> [!success]- Ответ
> error (default), warn. Plus `warn_if`/`error_if` thresholds (e.g., `>100` rows). Production critical = error, soft signals = warn.

> [!question] 4. Custom generic test syntax?
> [!success]- Ответ
> `{% test name(model, column_name) %} SELECT ... WHERE violation {% endtest %}`. В schema.yml: `tests: [name]`.

> [!question] 5. --store-failures для custom tests?
> [!success]- Ответ
> Записывает violating rows в audit table `dbt_test__failures.<test_name>`. Можно `SELECT *` для debug.

> [!question] 6. 100K violations — storage proблема?
> [!success]- Ответ
> Severity warn + warn_if/error_if + LIMIT. Production: alerting by ratio (>1% of total), не by absolute count.

> Confidence после: __ / 5
