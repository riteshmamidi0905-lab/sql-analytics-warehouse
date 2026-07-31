-- Top 3 products by revenue within each category, plus each product's share of
-- its category. Technique: ROW_NUMBER() and SUM() OVER (PARTITION BY ...);
-- outer filter emulates QUALIFY (unsupported in SQLite).
WITH prod_rev AS (
    SELECT p.product_id,
           p.name,
           p.category,
           ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue,
           SUM(oi.quantity) AS units
    FROM order_items oi
    JOIN orders o   ON o.order_id = oi.order_id AND o.status = 'completed'
    JOIN products p ON p.product_id = oi.product_id
    GROUP BY p.product_id, p.name, p.category
),
ranked AS (
    SELECT category, name, revenue, units,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rank_in_cat,
           ROUND(100.0 * revenue / SUM(revenue) OVER (PARTITION BY category), 1) AS pct_of_category
    FROM prod_rev
)
SELECT category, rank_in_cat, name, revenue, units, pct_of_category
FROM ranked
WHERE rank_in_cat <= 3
ORDER BY category, rank_in_cat;
