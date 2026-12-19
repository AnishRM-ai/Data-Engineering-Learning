-- Q6: Segment customers by how many completed orders they placed.
-- Concepts: multi-step CTEs, CASE bucketing
WITH per_customer AS (
    SELECT customer_key, COUNT(*) AS orders, SUM(line_total) AS revenue
    FROM fact_sales
    WHERE status = 'completed'
    GROUP BY customer_key
),
segmented AS (
    SELECT *,
        CASE WHEN orders >= 10 THEN 'loyal'
             WHEN orders >= 5  THEN 'regular'
             ELSE 'occasional' END AS segment
    FROM per_customer
)
SELECT segment,
       COUNT(*)                    AS customers,
       ROUND(AVG(revenue), 2)      AS avg_revenue,
       ROUND(SUM(revenue), 2)      AS total_revenue
FROM segmented
GROUP BY segment
ORDER BY total_revenue DESC;
