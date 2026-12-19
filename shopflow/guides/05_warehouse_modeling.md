# Guide 05: Model the Warehouse (Star Schema, Upserts, Idempotency)

**Goal:** reshape staging data into tables built for analysis, and make re-runs safe.

Code: `sql/01_schema.sql`, `sql/02_transform.sql`

## Concept: the star schema

```
                 dim_date
                    │
 dim_customer ── fact_sales ── dim_product
```

- **Fact table** (`fact_sales`): one row per *event* (an order line). Mostly numbers
  (`quantity`, `line_total`) plus keys pointing to dimensions.
- **Dimension tables** (`dim_*`): the *who/what/when* context (customer, product, date).
  Descriptive text you group and filter by.

Why not one giant table? Customer details would repeat on every order; fixing a country would
mean updating thousands of rows. In a star schema you fix it **once** in the dimension.

## Concept: surrogate vs natural keys

- **Natural key**: the ID from the source system (`customer_id = 'C0001'`).
- **Surrogate key**: an integer *we* generate (`customer_key`).

Facts join on surrogate keys. Reasons: they're small/fast, and they protect you if the source
system changes or reuses its IDs.

## Concept: constraints are free bug-catchers

Read `01_schema.sql`:

```sql
order_id  TEXT NOT NULL UNIQUE,
quantity  INTEGER NOT NULL CHECK (quantity > 0),
customer_key INTEGER NOT NULL REFERENCES dim_customer(customer_key)
```

The database itself refuses bad data. Your Python might have a bug; the constraint is the last
line of defence.

## Concept: idempotency with UPSERT

```sql
INSERT INTO dim_customer (customer_id, customer_name, ...)
SELECT ... FROM stg_customers WHERE 1 = 1
ON CONFLICT(customer_id) DO UPDATE SET customer_name = excluded.customer_name, ...;
```

"Insert; if that `customer_id` already exists, update it instead." Run it 1x or 100x: same result.
Test it: `tests/test_pipeline.py::test_pipeline_is_idempotent` runs the pipeline twice and asserts
row counts are unchanged.

> **Why this is the #1 pipeline skill:** pipelines fail halfway and get re-run constantly. If a
> re-run creates duplicates, your numbers silently become wrong.

## Concept: generating a date dimension with a recursive CTE

```sql
WITH RECURSIVE dates(d) AS (
    SELECT MIN(order_date) FROM stg_orders          -- start
    UNION ALL
    SELECT date(d, '+1 day') FROM dates              -- step
    WHERE d < (SELECT MAX(order_date) FROM stg_orders)  -- stop
)
```

It "loops" in SQL, producing one row per day. Then we derive year, quarter, weekday, etc.
Analysts can now group by `month_name` or `is_weekend` without any date math.

## Exercises

1. Query the warehouse: top 5 products by units sold (join `fact_sales` + `dim_product`).
2. Add `is_holiday` to `dim_date` (set `1` for Dec 25 and Jan 1). You'll edit both the schema and
   the transform. Note that `CREATE TABLE IF NOT EXISTS` won't alter an existing table. Delete
   `data/warehouse.db` and re-run. (Real systems use *migrations* for this; see Guide 08.)
3. Add a `dim_customer.signup_year` column using `strftime('%Y', signup_date)`.
4. **Experiment:** change a customer's country in `data/raw/customers.csv`, re-run, and confirm
   `dim_customer` updated rather than duplicated. (This overwrite behaviour is "SCD Type 1".
   Researching "SCD Type 2" is a great stretch goal.)
5. **Break it:** try inserting a fact row with a `customer_key` that doesn't exist.
   What error does SQLite raise? (`PRAGMA foreign_keys = ON` is why.)

## Checkpoint

Draw the star schema from memory and explain surrogate keys and idempotency to an imaginary
colleague.
