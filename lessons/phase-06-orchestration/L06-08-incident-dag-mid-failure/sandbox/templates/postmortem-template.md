# Postmortem — `incident_drill` mid-DAG failure

> Tone: blameless. Focus on system, not person. Целевая аудитория: команда + новичок через 6 месяцев.

## 1. Summary

3 предложения:
- Что произошло: _<DAG `incident_drill` упал в transform task'е из-за division by zero>_
- Кто пострадал: _<downstream warehouse не обновился; BI 1 час показывал stale данные>_
- Как починили: _<добавили guard на пустой input + freshness check как pre-flight>_

## 2. Timeline (UTC)

| Время | Событие |
|---|---|
| T+0 03:15 | Alert: `transform` FAILED |
| T+1 03:16 | On-call ack alert, открыл Airflow UI |
| T+5 03:20 | Containment: paused `consumer_dbt_marts` и `consumer_quality_checks` |
| T+15 03:30 | Diagnosed: ZeroDivisionError, fetch вернул 0 rows |
| T+20 03:35 | Root cause: source API в maintenance window (3:00-4:00 UTC) |
| T+25 03:40 | Mitigated: hot-fix transform с guard `if rows == 0: return {"avg": 0}` |
| T+45 04:00 | Recovered: re-run DAG, downstream unpaused |
| T+60 04:15 | Validated: warehouse rowcount совпадает с source |

## 3. Root cause analysis (5 whys)

1. **Why** transform failed? → ZeroDivisionError.
2. **Why** division by zero? → `rowcount = 0`.
3. **Why** rowcount = 0? → Source API вернул empty response.
4. **Why** API вернул empty? → Их maintenance window 03:00-04:00 UTC.
5. **Why** мы не знали? → Нет source freshness check как pre-flight в DAG'е.

## 4. Impact

- Stakeholders affected: _<BI team, marketing dashboard>_
- Data freshness gap: _<1 hour>_
- Financial impact: _<minimal — internal dashboards>_
- SLA breach: _<да/нет>_

## 5. What went well

- [ ] Alert сработал в течение 1 минуты после fail.
- [ ] Containment был быстрый (5 минут).
- [ ] Idempotent task → safe re-run без duplicates.
- [ ] Runbook backfill из L06-05 был под рукой.

## 6. What went wrong

- [ ] Нет freshness check для source API → нет ранней detection.
- [ ] Transform не защищался от empty input → fragile код.
- [ ] Не знали про maintenance window партнёра → нет communication channel.
- [ ] Postmortem template не был готов → пришлось писать с нуля под стресс.

## 7. Action items

| # | Type | Owner | Due | Item |
|---|---|---|---|---|
| 1 | Prevention | data-eng | T+1w | Добавить guard `if not rows: return early` во все transform tasks |
| 2 | Detection | data-eng | T+1w | dbt source freshness check как pre-flight в DAG (warn_after=2h) |
| 3 | Recovery | data-eng | T+2w | Документ "common partner outages" с recovery playbooks |
| 4 | Process | data-eng-mgr | T+2w | Sync с partner team про maintenance windows |

## 8. Лessons learned

- _<что добавили в playbook'и>_
- _<какие тесты теперь обязательны для new pipelines>_
- _<что обсудить на следующем sync>_
