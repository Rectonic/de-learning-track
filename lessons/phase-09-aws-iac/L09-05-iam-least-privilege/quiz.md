---
quiz_for: L09-05
---

# Quiz — L09-05

> [!question] 1. Из чего состоит IAM policy statement?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 4 ключевых части: **Principal** (кто, для resource-based), **Action** (что, e.g. `s3:GetObject`), **Resource** (на чём, ARN), **Condition** (когда, e.g. MFA, IP, VPCe). Плюс `Effect` (Allow/Deny) и опциональный `Sid`.

> [!question] 2. Identity-based vs resource-based policy.
> Confidence: ___/5
>
> > [!success]- Ответ
> > **Identity-based** прикрепляется к user/role/group: «этот principal может X на Y». **Resource-based** на самом ресурсе (S3 bucket policy, KMS): «принципал A может Y на этом ресурсе». Cross-account = нужны обе стороны: identity policy у caller'а + resource policy у owner'а.

> [!question] 3. Почему `Resource: "*"` опасен на S3?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Любой bucket в account'е доступен. Bug в коде, который читает не тот bucket, успешно отработает и может leakage'ом утащить чужие данные. Правильно: scope `arn:aws:s3:::retail360-*` или конкретные ARNs. Defense in depth.

> [!question] 4. Что такое STS AssumeRole и зачем pipeline trust policy?
> Confidence: ___/5
>
> > [!success]- Ответ
> > STS AssumeRole = временные credentials для role. Trust policy на role говорит: «эти principals могут assume меня». Для Glue/Lambda/EC2 — `Principal: Service: glue.amazonaws.com`. Без trust policy сервис не сможет действовать от имени role.

> [!question] 5. Какие IAM conditions полезны для DE pipeline?
> Confidence: ___/5
>
> > [!success]- Ответ
> > - `aws:SourceVpce` — только из VPC endpoint (запрет интернета).
> > - `aws:MultiFactorAuthPresent` — MFA для destructive actions.
> > - `aws:RequestedRegion` — ограничить регион.
> > - `s3:x-amz-server-side-encryption` — требовать SSE на upload.
> > - `aws:PrincipalTag/Project` — tag-based segmentation.

> [!question] 6. Как проверить IAM policy без реального запуска?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. `aws iam simulate-principal-policy` — CLI симуляция allow/deny.
> > 2. IAM Policy Simulator в Console (UI).
> > 3. AWS Access Analyzer — статический анализ на public/cross-account.
> > 4. `terraform validate` + `tfsec` — линт policy в IaC.
