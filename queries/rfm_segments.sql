-- RFM (Recency, Frequency, Monetary) scoring and customer segmentation.
-- Technique: correlated subquery for the anchor date, NTILE() quintile scoring,
-- and CASE-based segment labels.
WITH last_day AS (
    SELECT MAX(order_date) AS d FROM orders WHERE status = 'completed'
),
cust AS (
    SELECT o.customer_id,
           CAST(JULIANDAY((SELECT d FROM last_day)) - JULIANDAY(MAX(o.order_date)) AS INTEGER) AS recency_days,
           COUNT(DISTINCT o.order_id) AS frequency,
           ROUND(SUM(oi.quantity * oi.unit_price), 2) AS monetary
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
),
scored AS (
    SELECT customer_id, recency_days, frequency, monetary,
           6 - NTILE(5) OVER (ORDER BY recency_days ASC) AS r_score,  -- most recent = 5
           NTILE(5) OVER (ORDER BY frequency ASC)         AS f_score,
           NTILE(5) OVER (ORDER BY monetary  ASC)         AS m_score
    FROM cust
)
SELECT customer_id, recency_days, frequency, monetary,
       r_score, f_score, m_score,
       (r_score || f_score || m_score) AS rfm_cell,
       CASE
           WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
           WHEN f_score >= 4                  THEN 'Loyal'
           WHEN r_score >= 4                  THEN 'Promising'
           WHEN r_score <= 2 AND f_score >= 3 THEN 'At risk'
           WHEN r_score <= 2 AND f_score <= 2 THEN 'Hibernating'
           ELSE 'Needs attention'
       END AS segment
FROM scored
ORDER BY monetary DESC;
