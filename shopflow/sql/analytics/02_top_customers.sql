-- Q2: Top 10 customers by completed revenue.
-- Concepts: RANK() window function, aggregation, LIMIT
SELECT
    RANK() OVER (ORDER BY SUM(f.line_total) DESC) AS rnk,
    c.customer_name,
    c.country,
    COUNT(*)                        AS orders,
    ROUND(SUM(f.line_total), 2)     AS revenue
FROM fact_sales f
JOIN dim_customer c ON c.customer_key = f.customer_key
WHERE f.status = 'completed'
GROUP BY c.customer_key
ORDER BY rnk
LIMIT 10;
