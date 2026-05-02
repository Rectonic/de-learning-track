---
quiz_for: L09-08
---

# Quiz — L09-08

> [!question] 1. Какие 3 главных «оси» при выборе managed vs self-host?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. **Compute cost** ($/час).
> > 2. **Ops time** (часы на debugging/upgrades в неделю — обычно > compute cost у small team).
> > 3. **Lock-in** — что переезжает труднее: DAGs/код vs IAM/configs/monitoring.

> [!question] 2. Когда MWAA mw1.small имеет смысл vs Astronomer Cloud free tier?
> Confidence: ___/5
>
> > [!success]- Ответ
> > MWAA: AWS-native, нужны strict VPC/IAM controls, готов платить $360/мес base. Astronomer Cloud: best DX, latest Airflow, free до 5h workers/мес. Для **обучения 1 engineer 5 DAG'ов** — однозначно Astronomer Cloud free.

> [!question] 3. Decision rule: когда Glue, когда EMR Serverless?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Glue — простые ETL «Parquet → Parquet», Catalog integration native, OK с lag в Spark version. EMR Serverless — когда нужен latest Spark / explain plans / fast cold start (<1 мин с preinitialized capacity), prozrachное pricing per vCPU-hour.

> [!question] 4. Что входит в TCO кроме compute?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1) Storage (см. L09-07). 2) Data transfer (egress, NAT, cross-region). 3) Ops time. 4) Lock-in tax (migration cost). 5) Hire-ability (talent availability). Compute часто < 30% TCO.

> [!question] 5. Что обязательно должно быть в ADR?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Status, Context (constraints), Decision (одно предложение + детали), Consequences (+/-), Alternatives rejected (по каждому — почему не подошёл), Trigger to revisit (когда пересмотреть). Без последнего ADR гниёт.

> [!question] 6. Когда EKS Spark Operator — overkill?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Команда < 3 инженеров, нет k8s-expertise, < 100 DAG'ов / pipelines. Сложность EKS поглотит саму ценность от k8s-нативности. Для small team — managed (Glue/EMR Serverless) почти всегда правильнее.
