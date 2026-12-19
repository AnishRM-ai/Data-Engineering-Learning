-- Q4: Return rate per category.
-- Concepts: conditional aggregation (CASE inside SUM)
SELECT
    p.category,
    COUNT(*) AS orders,
    SUM(CASE WHEN f.status = 'returned' THEN 1 ELSE 0 END) AS returned,
    ROUND(100.0 * SUM(CASE WHEN f.status = 'returned' THEN 1 ELSE 0 END) / COUNT(*), 1)
        AS return_rate_pct
FROM fact_sales f
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY p.category
ORDER BY return_rate_pct DESC;
