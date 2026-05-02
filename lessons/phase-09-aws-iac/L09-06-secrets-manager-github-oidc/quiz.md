---
quiz_for: L09-06
---

# Quiz — L09-06

> [!question] 1. Что такое GitHub OIDC и какую проблему решает?
> Confidence: ___/5
>
> > [!success]- Ответ
> > OIDC = OpenID Connect, GitHub Actions для каждого workflow выдаёт JWT. AWS STS принимает JWT и возвращает short-lived credentials. **Решает:** долгоживущие AWS keys в GitHub Secrets — boli rotation, утечки, отсутствие audit trail per run.

> [!question] 2. Какие три условия обычно ставят в trust policy `sub` claim?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. Repo: `repo:OWNER/REPO`.
> > 2. Branch: `:ref:refs/heads/main` или environment: `:environment:prod`.
> > 3. Иногда aud: `sts.amazonaws.com`.
> > Anti-pattern: `repo:OWNER/REPO:*` — любая ветка/PR fork может assume.

> [!question] 3. Зачем `permissions: id-token: write` в workflow?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Без этого permission GitHub не выдаст JWT в workflow → `configure-aws-credentials` не сможет AssumeRoleWithWebIdentity. Это change в GitHub Actions security model: token write нужен явно.

> [!question] 4. Secrets Manager vs SSM Parameter Store SecureString — когда что?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **Secrets Manager:** auto-rotation (RDS native), cross-account через resource policy, secrets > 4KB. $0.40/секрет/мес.
> > **SSM SecureString:** дешёвый/free Standard, нет rotation, до 4KB. Хорош для config + некритичные API keys.

> [!question] 5. Почему нельзя `Resource: "*"` для `secretsmanager:GetSecretValue`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Compromise role → compromise ВСЕХ секретов в account'е. Pipeline должна читать только свои: `arn:aws:secretsmanager:*:*:secret:retail360/*`. Defense in depth: даже rce в pipeline не утащит чужие секреты.

> [!question] 6. Зачем `lifecycle { ignore_changes = [secret_string] }`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Реальное значение секрета не должно быть в Terraform state (его читают devs, его коммитит CI, оно в S3 backend). Terraform создаёт «оболочку» секрета с placeholder, реальное значение ставится вне Terraform (CLI, manual, secret manager rotation). `ignore_changes` — чтобы Terraform не пытался «откатить» обратно на placeholder.
