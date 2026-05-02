# Quiz — L05-05 Macros

> Confidence до: __ / 5

> [!question] 1. Когда писать macro?
> [!success]- Ответ
> Identical SQL fragment в 3+ models, cross-DB compat, parameterized generic test. Например `cents_to_dollars(col)`.

> [!question] 2. Когда НЕ macro?
> [!success]- Ответ
> Business логика — это model. 200 lines control flow — fragility, лучше base model + ref. Конкретная optimization — inline.

> [!question] 3. Как debug macros?
> [!success]- Ответ
> `dbt compile --select model` → `cat target/compiled/.../model.sql`. Видишь exact expanded SQL.

> [!question] 4. dbt-utils favorites?
> [!success]- Ответ
> `surrogate_key`, `dateadd`, `pivot`, `star` (select except), `union_relations` (combine schemas).

> [!question] 5. surrogate_key зачем?
> [!success]- Ответ
> Hash compound key (e.g. `[order_id, item_id]`) → single column. Used as PK для composite-grain models.

> Confidence после: __ / 5
