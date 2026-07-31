-- Cumulative revenue and a 3-month moving average.
-- Technique: SUM()/AVG() OVER with explicit window frames.
WITH order_value AS (
    SELECT substr(o.order_date, 1, 7) AS ym,
           SUM(oi.quantity * oi.unit_price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.order_id, ym
),
monthly AS (
    SELECT ym, ROUND(SUM(revenue), 2) AS revenue
    FROM order_value
    GROUP BY ym
)
SELECT ym,
       revenue,
       ROUND(SUM(revenue) OVER (ORDER BY ym
             ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS cumulative_revenue,
       ROUND(AVG(revenue) OVER (ORDER BY ym
             ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rev_3mo_moving_avg
FROM monthly
ORDER BY ym;
