# Guide 04: Load to Staging (SQLite + SQL basics)

**Goal:** get clean DataFrames into a database and explore them with SQL.

Code: `shopflow/load.py`, `sql/01_schema.sql`

## Why SQLite?

It's a full SQL database in a single file (`data/warehouse.db`), built into Python. Same SQL
skills as Postgres/Snowflake/BigQuery, zero setup. Later you can swap the engine (Guide 08).

## Staging tables

```python
df.to_sql("stg_orders", conn, if_exists="replace", index=False)
```

`stg_*` tables are **disposable**: dropped and recreated on every run. They are a landing pad so
SQL can take over the heavy lifting. Note the small but important line in `load_staging`:

```python
df = df.astype(object).where(df.notna(), None)   # pandas missing values -> real SQL NULL
```

## Poke at the database

After running the pipeline, open the DB in Python:

```python
import sqlite3, pandas as pd
conn = sqlite3.connect("data/warehouse.db")
pd.read_sql_query("SELECT * FROM stg_orders LIMIT 5", conn)
```

(or `sqlite3 data/warehouse.db` in a terminal, or the free "DB Browser for SQLite" app.)

## SQL refresher: warm-up queries on `stg_orders`

```sql
-- 1. Filtering and sorting
SELECT order_id, quantity, unit_price
FROM stg_orders
WHERE status = 'completed' AND quantity >= 3
ORDER BY unit_price DESC
LIMIT 10;

-- 2. Aggregation
SELECT status, COUNT(*) AS orders, ROUND(AVG(quantity), 2) AS avg_qty
FROM stg_orders
GROUP BY status;

-- 3. JOIN
SELECT c.country, COUNT(*) AS orders
FROM stg_orders o
JOIN stg_customers c ON c.customer_id = o.customer_id
GROUP BY c.country
ORDER BY orders DESC;

-- 4. HAVING (filter AFTER grouping)
SELECT customer_id, COUNT(*) AS n
FROM stg_orders
GROUP BY customer_id
HAVING COUNT(*) > 12;
```

**Remember the execution order** (it explains most beginner errors):
`FROM/JOIN -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT`.
That's why you can't use a `SELECT` alias inside `WHERE`.

## Exercises

1. Write a query: total quantity sold per product **name** (join `stg_products`).
2. Which country has the most customers? Fewest?
3. Find customers in `stg_customers` with **no orders** (`LEFT JOIN ... WHERE o.order_id IS NULL`).
4. Run `python -m shopflow.pipeline` twice. Do the `stg_` row counts change? Why/why not?
5. **Break it:** manually `DROP TABLE stg_orders;` then re-run the pipeline. It recovers. Why?
   (This is what "disposable" means.)

## Checkpoint

You can explain the difference between a staging table and a warehouse table.
