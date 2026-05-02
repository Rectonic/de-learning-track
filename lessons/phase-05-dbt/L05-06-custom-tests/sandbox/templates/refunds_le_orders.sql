-- Singular test: refunded amount per day must not exceed paid amount.

select
    order_date,
    sum(case when status = 'refunded' then amount_usd else 0 end) as refunded_usd,
    sum(case when status = 'paid' then amount_usd else 0 end) as paid_usd
from {{ ref('fct_orders') }}
group by order_date
having sum(case when status = 'refunded' then amount_usd else 0 end)
     > sum(case when status = 'paid' then amount_usd else 0 end)
