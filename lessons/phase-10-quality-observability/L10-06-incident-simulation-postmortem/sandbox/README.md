# Sandbox — L10-06

## Goal

Контроллируемая симуляция инцидента: ты сам ломаешь bronze CSV, наблюдаешь как (и где) сработали алерты, проходишь полный цикл response → postmortem → action items.

## Setup

Pre-requisite: уже работает stack из L10-04 (Marquez) + L10-05 (freshness/volume alerts) + dbt-проект из Phase 05.

```bash
cp data/customers.csv data/customers.original.csv
```

## Step 1 — Inject failure

```bash
python templates/inject_failure.py \
  --input data/customers.csv \
  --pct 30
# [INJECT] nullified 300/1000 (30.0%) → data/customers.broken.csv
```

Подмени файл, который читает ingest pipeline (или поправь путь в DAG):
```bash
mv data/customers.csv data/customers.clean.csv
mv data/customers.broken.csv data/customers.csv
```

## Step 2 — Trigger pipeline

```bash
# например, через Airflow CLI
astro dev start
astro dev run dags trigger retail360_daily

# либо напрямую dbt
dbt run --select +dim_customers
dbt run --select +mart_revenue_daily  # ожидаем падение, если есть not_null email
```

## Step 3 — Observe alerts

Должны сработать (в зависимости от того, что добавил в L10-05):
- `freshness_check.py` если mart stale > threshold.
- `volume_anomaly.sql` если null pct > baseline.
- dbt не упадёт само по себе — нужен test.

> Если ни один не сработал — это **главная находка урока**: твой stack пропускает silent failure 30% NULL. Заведи action item.

## Step 4 — Live timeline

```bash
cp templates/timeline_template.md incidents/INC-$(date +%Y-%m-%d)-null-spike/timeline.md
# Открой и пиши минута-в-минуту что делаешь
```

## Step 5 — Mitigate

Quick fix (выбери один):
1. Отключить тест: `dbt run --select mart_revenue_daily --vars 'allow_null_email: true'`
2. Coalesce в downstream model: `coalesce(email, 'unknown@unknown.com')`.
3. Restore good CSV: `mv data/customers.clean.csv data/customers.csv` + rerun.

Документируй какой выбрал и почему в timeline.

## Step 6 — Postmortem

В течение 48ч (для тренинга — сразу):
```bash
cp templates/null-spike-postmortem.md incidents/INC-$(date +%Y-%m-%d)-null-spike/postmortem.md
# Заполни все 9 секций своими данными
```

Проведи 5 Whys голосом или с AI (см. AI prompts в README.md).

## Step 7 — Action items + runbook

```bash
cp templates/runbook-template.md docs/runbooks/null-spike-dim-customers.md
# Заполни Quick check / Mitigation / Investigation
```

Создай JIRA-тикеты для каждого AI с owner + deadline.

## Cleanup

```bash
mv data/customers.clean.csv data/customers.csv
dbt run --select +dim_customers  # вернуть mart в чистое состояние
```

## Acceptance

- [ ] Failure injected, контролируемо: 30% NULL email.
- [ ] Хотя бы один alert сработал ИЛИ documented gap.
- [ ] Timeline.md заполнен минута-в-минуту.
- [ ] Postmortem заполнен по всем 9 секциям.
- [ ] 5 Whys приводит к системной причине, не "Иван забыл".
- [ ] Action items имеют owner + deadline + ticket.
- [ ] Runbook сохранён в `docs/runbooks/`.
- [ ] Bronze test добавлен (`not_null email`).
