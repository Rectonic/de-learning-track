---
quiz_for: L10-03
---

# Quiz — L10-03

> [!question] 1. Что такое 4 ключевых артефакта GX?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. **Datasource / Asset / Batch** — определение откуда и что валидировать. 2. **Expectation suite** — список правил. 3. **Validator** — runtime, прогоняет suite на batch. 4. **Checkpoint** — orchestrated «suite + action_list». **Data Docs** — HTML отчёт.

> [!question] 2. Чем GX отличается от dbt-expectations?
> Confidence: ___/5
>
> > [!success]- Ответ
> > GX — Python-first, работает на pandas/Spark/SQL **до или вместо** transformation, на ingest stage. dbt-expectations — внутри dbt, после transformation, через SQL macros. GX = ingest layer, dbt-expectations = DWH layer.

> [!question] 3. Где должен стоять GX checkpoint в pipeline?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Между **extract** и **load**. Если validate fail → не грузить в silver, отправить в quarantine + alert. Это первая линия обороны: bad batch не течёт в DWH.

> [!question] 4. Что делает action_list в checkpoint?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Список действий после validate: store_validation_result (сохранить json результат), update_data_docs (HTML отчёт), slack_notification, email, custom Python action. Декларативный pipeline после валидации.

> [!question] 5. Почему `discard_failed_expectations=True` опасен?
> Confidence: ___/5
>
> > [!success]- Ответ
> > При save suite GX выкидывает expectations, которые провалились на текущем batch. Suite молча уменьшается → меньше protection. Anti-pattern: тесты «исчезают». Всегда False для production suites.

> [!question] 6. Какие 3 риска при коммите GX project?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. Закомитить **batch data** (raw CSV с PII) — должно быть в .gitignore. 2. Опубликовать **Data Docs в public S3** — leak schema (info disclosure). 3. **Suite × 100 expectations** — неуправляемо, держать 10-20.
