# FinOps Runbook — Retail 360

## Quarterly review ritual

**When:** First Monday of каждого quarter
**Who:** DE Lead + 1 rotating engineer
**Duration:** 2h
**Output:** updated `cost-model.md` + Action items

### Steps

1. **Pull last 3 months actuals** из Cost Explorer (per-tag filter `Project=retail360`).
2. **Compare to model**: actual vs predicted, % drift per component.
3. **Identify top-3 growers** (largest absolute increase MoM).
4. **Identify top-3 underused**: utilization < 30% — кандидаты на shrinking.
5. **Update unit economics**: $/order, $/query за последний Q.
6. **Action items**: 2 quick wins + 1 systemic — tickets с deadlines.
7. **Update cost-model.md** для следующего Q.

## "Bill вырос на 30% MoM" — что делать

### Triage (15 мин)

1. Open AWS Cost Explorer, set filter: `last month` vs `this month`, group by Service.
2. Identify top growth contributor.
3. Check: "это event-driven (трафик вырос?) или structural (кто-то задеплоил new resource?)".

### Investigation paths

| Symptom | Most likely | Check |
|---|---|---|
| S3 grew 50% | Forgotten lifecycle / Versioning explosion | `aws s3api list-buckets` + storage lens |
| Athena scan grew 3× | New unpartitioned table OR retroactive query от analyst | Athena query history, top scanned tables |
| EMR Serverless grew 2× | Retried failed jobs (idempotency bug) OR new heavy job | Airflow DAG run history, EMR app logs |
| MSK grew 50% | Kafka producer бага OR new topic с retention бесконечным | MSK metrics, kafka-topics --describe |
| NAT Gateway grew | Egress bug (new outbound traffic) OR cross-AZ traffic | VPC Flow Logs |
| CloudWatch grew | Logs retention forever OR debug logging в prod | log groups list, retention check |

### Mitigation

1. **Rollback** suspicious recent change if possible.
2. **Apply throttling**: `bytes_scanned_cutoff_per_query` для Athena, MSK quotas.
3. **Add anomaly detection** на growth pattern.
4. **Document** в `cost-incidents/INC-YYYY-MM-DD-<symptom>.md`.

## "Athena query потратил $50" — incident

1. Open workgroup history → identify query.
2. Reach out to analyst — было ли это намеренно?
3. Если нет: tighten `bytes_scanned_cutoff_per_query`.
4. Если намеренно: рассмотри precompute (mat view, dbt mart).

## "Forgotten resource" detection

Monthly:
```bash
# Resources without Project tag
aws resourcegroupstaggingapi get-resources \
  --tag-filters Key=Project,Values=retail360 \
  --resource-type-filters s3,ec2:instance,rds:db,emr-serverless:application

# Idle EC2 (CPU < 5% за 7 дней)
aws cloudwatch get-metric-statistics \
  --namespace AWS/EC2 --metric-name CPUUtilization ...
```

## Defendable rules

1. **No always-on dev environment** — shutdown nights/weekends.
2. **All resources tagged** — без tag → не deployable (CI gate).
3. **Cost-impact estimate в каждом PR** через Infracost или manual.
4. **Quarterly review unmissable** — если skip, costs growing silently.
5. **CFO reach в Slack #data-finops** — открытый канал, не closed door.
