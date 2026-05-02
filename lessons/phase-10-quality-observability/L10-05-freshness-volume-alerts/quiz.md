# Quiz — L10-05

> Confidence до: __/5  →  после: __/5

> [!question] 1. Чем freshness отличается от volume?
> Какие инциденты ловит каждый?

> [!success]- Ответ
> **Freshness** = "насколько свежие данные" (`now() - max(event_time)`). Ловит: pipeline не запустился, Kafka consumer завис, scheduler down, schema-change блокирует insert.
> **Volume** = "сколько строк пришло" (`COUNT(*)` per partition). Ловит: pipeline отработал, но source отдал меньше — upstream API down, schema-фильтр выкинул строки, producer задеплоил баг.
> Они независимы: freshness ОК + volume DROP = silent failure (хуже всего, бизнес не подозревает).

> [!question] 2. Почему naive volume check `rows < 1000 → alert` плохой?
> Что используем вместо?

> [!success]- Ответ
> Naive не учитывает естественные циклы: weekend трафик 30% от weekday → Sunday alert каждую неделю → команда mute-ает канал → пропускает реальный инцидент.
> Лучше: rolling 14-day baseline + 3-sigma bounds + DoW-aware (mean/stddev по дням недели). Альтернатива: percentile-based (`< P5 baseline` = LOW).

> [!question] 3. SLO vs SLA: дай определение и пример из Retail 360.

> [!success]- Ответ
> **SLO** = внутренняя цель. Пример: "freshness `fct_orders` < 1ч в 99.5% времени за месяц". Команда измеряет, отчитывается, тратит error budget.
> **SLA** = внешнее обещание (контракт). Пример: "DE команда обещает downstream BI команде, что `mart_revenue` доступен в 06:00 utc в 99% дней; иначе 1 day остаток на retainer compensation".
> Error budget = `1 - SLO`. SLO 99.5% = 3.6 часа budget/мес. Сожгли — freeze фич, фокус на reliability.

> [!question] 4. Pipeline зелёный, dbt run success, GE checkpoint passed, но `mart_revenue` пустой за сегодня. Что упустили?

> [!success]- Ответ
> **Silent failure**. Все тесты прошли, потому что пустой результат не нарушает их (NULL не нарушение если nullable, range "amount > 0" не падает на 0 строк, FK не падает на пустоте).
> Что должно было сработать: **volume threshold** на `fct_orders` (`expect_table_row_count_to_be_between(min_value=4000)`) + **freshness check** (`MAX(event_time)` против `now() - 6h`). Один из них поймал бы проблему до того, как бизнес заметил.

> [!question] 5. Что такое alert grouping и почему критично?

> [!success]- Ответ
> Если падает один upstream, downstream может тригернуть 50 моделей × 3 теста = 150 алертов за минуту. Команда не может разобрать → отключают канал → пропускают P0.
> Grouping = объединить связанные alert в один по правилу (одинаковая root cause, тот же job/dataset, временное окно). Реализация: Alertmanager `group_by`, или в Airflow — single callback на DAG-уровне вместо per-task.
> Дополнительно: **suppression** (P0 горит → P2/P3 от того же job заглушены), **hysteresis** (trigger требует 2 consecutive breach, не флапит).

> [!question] 6. Какой канал выбрать для freshness alert на P2?

> [!success]- Ответ
> Slack `#data-alerts`, не PagerDuty. P2 не блокирует бизнес, не нужно поднимать oncall ночью. Ответ ожидается в течение рабочего дня.
> Если P2 эскалируется (>24ч без ack или ухудшается до P1) — авто-промоушен в PagerDuty через Alertmanager rules.
