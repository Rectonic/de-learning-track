-- 4 функции ранжирования рядом — увидеть разницу.

WITH customer_rev AS (
    SELECT
        customer_id,
        c.country,
        sum(o.amount_cents) AS rev_cents
    FROM orders o
    JOIN customers c USING (customer_id)
    WHERE o.status NOT IN ('cancelled', 'returned')
    GROUP BY customer_id, c.country
)
SELECT
    customer_id,
    country,
    rev_cents,
    row_number() OVER (PARTITION BY country ORDER BY rev_cents DESC) AS rn,
    rank()       OVER (PARTITION BY country ORDER BY rev_cents DESC) AS rk,
    dense_rank() OVER (PARTITION BY country ORDER BY rev_cents DESC) AS drk,
    ntile(10)    OVER (PARTITION BY country ORDER BY rev_cents DESC) AS decile
FROM customer_rev
ORDER BY country, rn;
