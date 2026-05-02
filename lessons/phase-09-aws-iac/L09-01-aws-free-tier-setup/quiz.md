---
quiz_for: L09-01
---

# Quiz — L09-01

> [!question] 1. Почему root account нельзя использовать для daily work?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Root имеет неограниченный доступ ко всему (биллинг, account closure, MFA reset). Если ключи root утекут — компрометация всего account. IAM users можно ограничить policy, можно отозвать ключи. Root оставляем только для немногих операций (закрыть account, поменять support plan), всегда с MFA.

> [!question] 2. Что произойдёт без `--profile` flag в CLI?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Используется `default` profile (если есть) или env vars `AWS_*`. Опасно: можно случайно выполнить команду в **другом** account (e.g. prod вместо dev). Дисциплина: всегда явно указывать `--profile` или `export AWS_PROFILE=...`.

> [!question] 3. Какие три самых частых источника unexpected cost для DE learners?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. **NAT Gateway** ($0.045/час даже idle ≈ $32/мес) — оставленный после Terraform plan.
> > 2. **EMR/EC2 кластер** забыт running.
> > 3. **S3 Standard на больших данных** без lifecycle policy (логи, raw zone). Иногда добавь Glue crawler по cron каждый час.

> [!question] 4. Что такое AWS Budget alarm и почему важно ставить на $1 и $5?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Budget — отдельный сервис AWS Budgets, шлёт email/SNS при пересечении threshold. $1 — early warning (что-то пошло не так в Free Tier), $5 — action threshold (стоп всё, разбираемся). Это **не** auto-shutdown, только notification — но позволяет реагировать в первые часы, а не получить $300 bill через месяц.

> [!question] 5. Что хранится в `~/.aws/config` vs `~/.aws/credentials`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > - `credentials` — `aws_access_key_id`, `aws_secret_access_key` per profile (sensitive).
> > - `config` — region, output format, role_arn (для AssumeRole), source_profile, sso_* configs.
> > Разделение позволяет делиться `config` (через repo) и держать `credentials` локально secret.

> [!question] 6. Что НЕ входит в Free Tier и о чём нужно помнить с первого дня?
> Confidence: ___/5
>
> > [!success]- Ответ
> > - **NAT Gateway, VPC Endpoints (Interface)** — платно сразу.
> > - **Secrets Manager** — $0.40/секрет/мес.
> > - **EMR Persistent кластер** — час running уже стоит.
> > - **CloudTrail multi-region trail** > 1 — платно.
> > - **Athena scans > Free Tier** — $5/TB scanned.
> > Всегда смотри pricing page до развёртывания.

---

## После quiz

- Ошибся → `anki.csv`, особенно про NAT Gateway и budget thresholds.
