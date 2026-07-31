-- Monthly signup-cohort retention: for each signup-month cohort, the share of
-- customers who placed an order N months later.
-- Technique: CTEs, a self-derived month index, and a size join.
WITH cohort AS (
    SELECT customer_id, substr(signup_date, 1, 7) AS cohort_month
    FROM customers
),
activity AS (
    SELECT DISTINCT o.customer_id, substr(o.order_date, 1, 7) AS order_month
    FROM orders o
    WHERE o.status = 'completed'
),
sizes AS (
    SELECT cohort_month, COUNT(*) AS cohort_size
    FROM cohort
    GROUP BY cohort_month
),
joined AS (
    SELECT c.cohort_month,
           (CAST(substr(a.order_month, 1, 4) AS INTEGER) * 12 + CAST(substr(a.order_month, 6, 2) AS INTEGER))
         - (CAST(substr(c.cohort_month, 1, 4) AS INTEGER) * 12 + CAST(substr(c.cohort_month, 6, 2) AS INTEGER)) AS month_offset,
           a.customer_id
    FROM cohort c
    JOIN activity a ON a.customer_id = c.customer_id
)
SELECT j.cohort_month,
       j.month_offset,
       COUNT(DISTINCT j.customer_id) AS active_customers,
       s.cohort_size,
       ROUND(100.0 * COUNT(DISTINCT j.customer_id) / s.cohort_size, 1) AS retention_pct
FROM joined j
JOIN sizes s ON s.cohort_month = j.cohort_month
WHERE j.month_offset >= 0
GROUP BY j.cohort_month, j.month_offset, s.cohort_size
ORDER BY j.cohort_month, j.month_offset;
