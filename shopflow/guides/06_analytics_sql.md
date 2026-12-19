# Guide 06: Answer Business Questions with SQL

**Goal:** use the warehouse the way analysts do, and master CTEs and window functions.

Code: `sql/analytics/*.sql`, run with `python -m shopflow.report` (or `... report 02` for one)

The whole point of the pipeline is that these queries are now **short and easy**. Compare:
without the star schema each would need string cleaning, dedupe, and date math inline.

## The six questions

### Q1: Monthly revenue + running total: *window functions*
```sql
SUM(SUM(f.line_total)) OVER (ORDER BY d.year, d.month) AS running_total
```
The inner `SUM` is the normal aggregate (per month). The outer `SUM() OVER (...)` accumulates
those monthly totals. **Window functions calculate across related rows *without collapsing them***.

### Q2: Top customers: `RANK()`
```sql
RANK() OVER (ORDER BY SUM(f.line_total) DESC) AS rnk
```
Ties share a rank. Variants to learn: `ROW_NUMBER()` (never ties), `DENSE_RANK()` (no gaps).

### Q3: Category share of revenue: *grand total in a window*
```sql
100.0 * SUM(f.line_total) / SUM(SUM(f.line_total)) OVER ()
```
`OVER ()` with nothing inside = "the whole result". Perfect for percentages.

### Q4: Return rate: *conditional aggregation*
```sql
SUM(CASE WHEN f.status = 'returned' THEN 1 ELSE 0 END)
```
`CASE` inside an aggregate is the Swiss-army knife of analytics SQL.

### Q5: Month-over-month growth: *CTE + LAG*
```sql
WITH monthly AS (...)
SELECT ..., LAG(revenue) OVER (ORDER BY year, month) AS prev_revenue ...
```
A **CTE** (`WITH name AS (...)`) names an intermediate result, like a variable for a query. It
makes complex SQL readable top-to-bottom. `LAG` looks at the *previous* row.

### Q6: Customer segments: *multi-step CTEs*
Step 1: per-customer totals. Step 2: label with `CASE`. Step 3: summarise per label.
Read it bottom-up and top-down until it clicks.

## Pattern: how to write a hard query

1. State the question in one sentence.
2. Decide the **grain** (one row per what?).
3. Start from the fact table, `JOIN` the dimensions you need.
4. Filter (`WHERE`), group (`GROUP BY`), then add windows/CTEs last.
5. Build incrementally: run after every change.

## Exercises (write these as new files `07_*.sql`, `08_*.sql` ... in `sql/analytics/`)

1. **Best-selling product per category.** (Hint: `ROW_NUMBER() OVER (PARTITION BY category ORDER BY units DESC)`
   in a CTE, then keep rank 1.)
2. **Weekend vs weekday revenue** using `dim_date.is_weekend`.
3. **Revenue by country and quarter** (join three tables).
4. **Average days between a customer's first and last order** (CTE with `MIN`/`MAX` dates).
5. **7-order moving average** of `line_total` using
   `AVG(line_total) OVER (ORDER BY date_key, sales_key ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`.
6. **Stretch:** customers who ordered in 3 consecutive months. (Think `LAG` twice.)

## Checkpoint

You can explain the difference between `GROUP BY` and a window function, and write a CTE from
scratch without looking.
