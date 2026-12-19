-- Q5: Month-over-month revenue growth.
-- Concepts: CTE (WITH), LAG() window function
WITH monthly AS (
    SELECT d.year, d.month, SUM(f.line_total) AS revenue
    FROM fact_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    WHERE f.status = 'completed'
    GROUP BY d.year, d.month
)
SELECT
    year, month,
    ROUND(revenue, 2) AS revenue,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year, month))
          / LAG(revenue) OVER (ORDER BY year, month), 1) AS mom_growth_pct
FROM monthly
ORDER BY year, month;
