-- Q1: Revenue per month with a running total.
-- Concepts: JOIN, GROUP BY, window function SUM() OVER (ORDER BY ...)
SELECT
    d.year,
    d.month,
    ROUND(SUM(f.line_total), 2)                                   AS revenue,
    ROUND(SUM(SUM(f.line_total)) OVER (ORDER BY d.year, d.month), 2) AS running_total
FROM fact_sales f
JOIN dim_date d ON d.date_key = f.date_key
WHERE f.status = 'completed'
GROUP BY d.year, d.month
ORDER BY d.year, d.month;
