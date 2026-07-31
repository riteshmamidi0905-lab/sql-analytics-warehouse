-- New vs returning revenue by month.
-- Technique: ROW_NUMBER() over each customer's orders to flag the first purchase,
-- then aggregate revenue by month and customer type.
WITH completed AS (
    SELECT o.order_id, o.customer_id, o.order_date,
           ROW_NUMBER() OVER (PARTITION BY o.customer_id
                              ORDER BY o.order_date, o.order_id) AS purchase_seq
    FROM orders o
    WHERE o.status = 'completed'
),
order_val AS (
    SELECT c.customer_id,
           substr(c.order_date, 1, 7) AS ym,
           CASE WHEN c.purchase_seq = 1 THEN 'new' ELSE 'returning' END AS customer_type,
           SUM(oi.quantity * oi.unit_price) AS revenue
    FROM completed c
    JOIN order_items oi ON oi.order_id = c.order_id
    GROUP BY c.order_id, c.customer_id, ym, customer_type
)
SELECT ym,
       customer_type,
       COUNT(*) AS orders,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (PARTITION BY ym), 1) AS pct_of_month
FROM order_val
GROUP BY ym, customer_type
ORDER BY ym, customer_type;
