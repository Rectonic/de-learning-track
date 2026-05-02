# Quiz — L11-03

> Confidence до: __/5  →  после: __/5

> [!question] 1. Чем отличается AWS bill от cost model?
> Когда какой использовать?

> [!success]- Ответ
> **AWS bill** = что **уже потратил**. Историческое.
> **Cost model** = что **должно стоить** при типичной нагрузке. Теоретическое, derived from architecture + volume.
> Использование: cost model для defense capstone (predicted), bill — для quarterly review (actual). Разница между ними — debug задача (где утечка / где над-спрогнозировал).

> [!question] 2. Назови 3 cost canaries — сервисы которые могут вырваться в 10×.

> [!success]- Ответ
> 1. **NAT Gateway** — $32/мес idle + $0.045/GB egress, cross-AZ multiplier. Mitigation: VPC endpoints для S3/DynamoDB; single AZ NAT в dev.
> 2. **Athena scan на unpartitioned table** — $5/TB, full scan легко даёт $50+ на одном запросе. Mitigation: `bytes_scanned_cutoff_per_query` + partition projection.
> 3. **CloudWatch Logs без retention** — $0.03/GB-месяц forever, накапливается невидимо. Mitigation: lifecycle to S3 IA после 30d.
> Также: cross-region transfer $0.02/GB; EMR EC2 forgotten cluster $200/день; S3 Versioning без expire noncurrent.

> [!question] 3. Fixed vs Variable cost — дай пример каждого и optimization подход.

> [!success]- Ответ
> **Fixed**: MWAA Small ($360/мес always-on), Marquez VM, NAT Gateway, Secrets Manager. Платишь даже без работы. Optimize: shrink size, shutdown в нерабочее (dev only).
> **Variable**: Athena scans, EMR Serverless workers, S3 requests. Платишь по факту. Optimize: меньше data scanned (partition pruning, compression), меньше jobs (incremental), меньше storage (lifecycle).
> **Mixed**: MSK Serverless = base hourly + per-GB.

> [!question] 4. Что такое unit economics и почему важно для defense?

> [!success]- Ответ
> Total $/мес — boring. **$/business-event** — то что бизнес понимает.
> Примеры: $/order processed, $/active user, $/query.
> Defense: "1 заказ обходится $0.005. Если volume 10x — scale linearly до $10k/мес. Snowflake equivalent — $25k/мес".
> Без unit economics невозможно сказать "scale economic" vs "scale unsustainable".

> [!question] 5. Зачем tagging discipline?
> Без неё что не сможешь сделать?

> [!success]- Ответ
> Без tags Cost Explorer показывает aggregate "EC2 = $X" — нельзя понять "какой именно проект потратил".
> Required tags: Project, Environment, Component, Owner, CostCenter.
> Без них:
> - Не сможешь chargeback в multi-team org.
> - Не сможешь рассчитать unit economics per-component.
> - Не сможешь идентифицировать forgotten resources (нет owner — нет ответа кому tap).
> - Cost growth расследование занимает в 10× больше времени.

> [!question] 6. CFO спросил "почему $1700, не $500?". Что отвечать (2-3 sentences)?

> [!success]- Ответ
> "Top-3 cost — Athena $400 (заменяет Snowflake $2500), MWAA $360 (orchestration NFR1 мин), MSK $200 (real-time fraud F4). Если бизнес сдвинет fraud SLO с 5min до 30min — экономим $300/мес. На текущем SLO платформа стоит $0.005/order, что 60% дешевле Snowflake-варианта".
> Pattern: top-3 cost → tied к requirement → tradeoff knob → unit economics comparison.
