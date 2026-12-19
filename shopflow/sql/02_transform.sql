-- Staging (stg_*) -> warehouse (dim_*, fact_*).
-- Every statement is an UPSERT, so running the pipeline twice gives the
-- same result as running it once. That property is called IDEMPOTENCY.
-- (WHERE 1=1 is needed by SQLite so ON CONFLICT parses after INSERT..SELECT.)

INSERT INTO dim_customer (customer_id, customer_name, email, country, signup_date)
SELECT customer_id, customer_name, email, country, signup_date
FROM stg_customers
WHERE 1 = 1
ON CONFLICT(customer_id) DO UPDATE SET
    customer_name = excluded.customer_name,
    email         = excluded.email,
    country       = excluded.country,
    signup_date   = excluded.signup_date;

INSERT INTO dim_product (product_id, product_name, category, list_price)
SELECT product_id, product_name, category, unit_price
FROM stg_products
WHERE 1 = 1
ON CONFLICT(product_id) DO UPDATE SET
    product_name = excluded.product_name,
    category     = excluded.category,
    list_price   = excluded.list_price;

-- Date dimension generated with a RECURSIVE CTE: no source file needed.
WITH RECURSIVE dates(d) AS (
    SELECT MIN(order_date) FROM stg_orders
    UNION ALL
    SELECT date(d, '+1 day') FROM dates
    WHERE d < (SELECT MAX(order_date) FROM stg_orders)
)
INSERT OR IGNORE INTO dim_date
    (date_key, full_date, year, quarter, month, month_name, day_of_week, is_weekend)
SELECT
    CAST(strftime('%Y%m%d', d) AS INTEGER),
    d,
    CAST(strftime('%Y', d) AS INTEGER),
    (CAST(strftime('%m', d) AS INTEGER) + 2) / 3,
    CAST(strftime('%m', d) AS INTEGER),
    substr('JanFebMarAprMayJunJulAugSepOctNovDec',
           (CAST(strftime('%m', d) AS INTEGER) - 1) * 3 + 1, 3),
    CAST(strftime('%w', d) AS INTEGER),
    CASE WHEN strftime('%w', d) IN ('0', '6') THEN 1 ELSE 0 END
FROM dates
WHERE d IS NOT NULL;

INSERT INTO fact_sales
    (order_id, customer_key, product_key, date_key,
     quantity, unit_price, line_total, status)
SELECT
    o.order_id,
    c.customer_key,
    p.product_key,
    CAST(strftime('%Y%m%d', o.order_date) AS INTEGER),
    o.quantity,
    o.unit_price,
    ROUND(o.quantity * o.unit_price, 2),
    o.status
FROM stg_orders o
JOIN dim_customer c ON c.customer_id = o.customer_id
JOIN dim_product  p ON p.product_id  = o.product_id
WHERE 1 = 1
ON CONFLICT(order_id) DO UPDATE SET
    quantity   = excluded.quantity,
    unit_price = excluded.unit_price,
    line_total = excluded.line_total,
    status     = excluded.status;
