-- Q3: What share of revenue does each category contribute?
-- Concepts: SUM() OVER () for a grand total, percentages
SELECT
    p.category,
    ROUND(SUM(f.line_total), 2) AS revenue,
    ROUND(100.0 * SUM(f.line_total) / SUM(SUM(f.line_total)) OVER (), 1) AS pct_of_total
FROM fact_sales f
JOIN dim_product p ON p.product_key = f.product_key
WHERE f.status = 'completed'
GROUP BY p.category
ORDER BY revenue DESC;
