---
quiz_for: L10-01
---

# Quiz — L10-01

> [!question] 1. Перечисли 6 quality dimensions.
> Confidence: ___/5
>
> > [!success]- Ответ
> > Completeness, Validity, Accuracy, Consistency, Timeliness, Uniqueness. Мнемоника CVACTU.

> [!question] 2. Чем accuracy отличается от validity?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **Validity** = соответствие формату/типу/range («amount > 0», email регулярка). **Accuracy** = соответствие реальному миру («revenue в DWH сходится с банковским statement»). Validity тестируется в dbt сразу, accuracy требует reconcile с source-of-truth.

> [!question] 3. SLA vs SLO vs SLI — определи каждое.
> Confidence: ___/5
>
> > [!success]- Ответ
> > **SLI** (indicator) = numerical measure (freshness lag в минутах). **SLO** (objective) = target внутри (lag < 60 min для 99% дней). **SLA** (agreement) = consumer-facing промис, нарушение = $$$. Без SLI → нет SLO → alert «на всё».

> [!question] 4. Что входит в P0, чего нет в P1?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **P0** = production data product сломан, exec видит пустые dashboards / wrong numbers, нужен page и all-hands. **P1** = критичный downstream сломан, business decision blocked но не exec-level. P0 будит ночью, P1 — в течение дня.

> [!question] 5. Какие 4 anti-pattern'а quality системы?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. «Все тесты P1» — alert fatigue. 2. Нет owner per tier. 3. Нет escalation path (P0 → #data в 11pm никого). 4. «Quality = только dbt tests» — забыли freshness, schema drift, reconcile.

> [!question] 6. К какому dimension относятся: NOT NULL test? unique() test? freshness check? row count vs source?
> Confidence: ___/5
>
> > [!success]- Ответ
> > NOT NULL → completeness (или validity если NULL = invalid value). unique → uniqueness. freshness check → timeliness. row count vs source → completeness.
