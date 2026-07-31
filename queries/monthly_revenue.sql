-- Monthly net revenue with month-over-month growth.
-- Technique: CTEs + LAG() window function for period-over-period comparison.
WITH order_value AS (
    SELECT o.order_id,
           substr(o.order_date, 1, 7) AS ym,
           SUM(oi.quantity * oi.unit_price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.order_id, ym
),
monthly AS (
    SELECT ym,
           ROUND(SUM(revenue), 2) AS revenue,
           COUNT(*) AS orders
    FROM order_value
    GROUP BY ym
)
SELECT ym,
       revenue,
       orders,
       ROUND(revenue - LAG(revenue) OVER (ORDER BY ym), 2) AS mom_change,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY ym))
             / NULLIF(LAG(revenue) OVER (ORDER BY ym), 0), 1) AS mom_pct
FROM monthly
ORDER BY ym;
