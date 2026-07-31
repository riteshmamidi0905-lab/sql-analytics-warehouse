-- Customer lifetime value with decile bucketing and ranking.
-- Technique: aggregation + NTILE() and RANK() window functions.
WITH cust_rev AS (
    SELECT o.customer_id,
           COUNT(DISTINCT o.order_id) AS orders,
           ROUND(SUM(oi.quantity * oi.unit_price), 2) AS ltv
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
)
SELECT cr.customer_id,
       c.channel,
       c.country,
       cr.orders,
       cr.ltv,
       NTILE(10) OVER (ORDER BY cr.ltv) AS ltv_decile,      -- 10 = highest-value 10%
       RANK()    OVER (ORDER BY cr.ltv DESC) AS ltv_rank
FROM cust_rev cr
JOIN customers c ON c.customer_id = cr.customer_id
ORDER BY cr.ltv DESC;
