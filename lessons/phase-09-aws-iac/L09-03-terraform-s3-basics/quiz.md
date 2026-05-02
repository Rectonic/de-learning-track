---
quiz_for: L09-03
---

# Quiz — L09-03

> [!question] 1. Что делает `terraform init`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1) Скачивает providers (AWS, random) в `.terraform/`. 2) Инициализирует backend (local или S3). 3) Создаёт `.terraform.lock.hcl` с фиксацией версий. 4) При смене backend — предлагает migrate state.

> [!question] 2. Чем отличается `plan` от `apply`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > `plan` — read-only diff: что Terraform хочет создать/изменить/удалить, без побочных эффектов. `apply` — выполняет API calls и обновляет state. Лучшая практика: `plan -out=tfplan` → ревью → `apply tfplan` (атомарно применяет именно показанный план).

> [!question] 3. Что такое drift и как от него защищаться?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Drift = state в Terraform отстаёт от реального состояния AWS (кто-то поправил через Console). На следующем `plan` Terraform пытается «откатить» изменения. Защита: 1) запрет manual changes в prod, 2) IAM ограничивает write для людей, только Terraform service role, 3) periodic `terraform plan` в CI.

> [!question] 4. Зачем S3 + DynamoDB для remote state?
> Confidence: ___/5
>
> > [!success]- Ответ
> > S3 = shared storage для `terraform.tfstate` (команда видит одну истину, версионирование). DynamoDB table с PK `LockID` = distributed lock — два `apply` параллельно физически не запустятся. Без lock — race condition повредит state.

> [!question] 5. Bootstrap problem: как создать bucket для tfstate, если для tfstate нужен bucket?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Решается «снаружи Terraform»: создаёшь bucket + DynamoDB CLI-командами или мини-Terraform с `local` backend, который сам себе создаёт infra. Затем добавляешь `backend "s3"` block в основной код и делаешь `terraform init -migrate-state`. Bootstrap stack живёт отдельно.

> [!question] 6. Почему `aws_s3_bucket_public_access_block` критичен?
> Confidence: ___/5
>
> > [!success]- Ответ
> > По умолчанию S3 bucket может стать public через ACL или bucket policy. PAB — обязательная страховочная сетка: блокирует public access на 4 уровнях (block ACLs, block policy, ignore public ACLs, restrict public buckets). Один из самых частых источников data leaks AWS — public S3 bucket.
