# Quiz — L05-08 Exposures & metrics

> Confidence до: __ / 5

> [!question] 1. Exposure что такое?
> [!success]- Ответ
> Метаданные о downstream consumer (dashboard, ML model, API). Не materializes. Lineage до consumer → видно что breakнётся при model change.

> [!question] 2. 5 типов exposure?
> [!success]- Ответ
> dashboard, notebook, analysis, ml, application.

> [!question] 3. `dbt build --select +exposure:X` что делает?
> [!success]- Ответ
> Builds + tests все upstream от exposure. Полезно: обновить именно то, что нужно для weekly dashboard.

> [!question] 4. Semantic layer / metrics зачем?
> [!success]- Ответ
> Single source of truth для KPI definition (`weekly_revenue`). Используется BI tools, ad-hoc queries — same calc. Не каждый аналитик пишет свою формулу.

> [!question] 5. Measure vs metric?
> [!success]- Ответ
> Measure: aggregate на semantic_model (sum amount_usd). Metric: композиция measures + filters + dimensions (weekly revenue: sum measure by week).

> [!question] 6. Stakeholder: что breaкается если убрать column?
> [!success]- Ответ
> `dbt ls --select +column:X --resource-type exposure`. Перечисляет affected consumers. Без exposures — gut feeling.

> Confidence после: __ / 5
