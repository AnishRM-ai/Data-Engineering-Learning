-- Warehouse schema (a "star schema"): one fact table surrounded by dimensions.
-- CREATE TABLE IF NOT EXISTS makes this safe to run on every pipeline run.

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key  INTEGER PRIMARY KEY AUTOINCREMENT,  -- surrogate key (ours)
    customer_id   TEXT NOT NULL UNIQUE,               -- natural key (from source)
    customer_name TEXT NOT NULL,
    email         TEXT,
    country       TEXT NOT NULL,
    signup_date   TEXT
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_key   INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id    TEXT NOT NULL UNIQUE,
    product_name  TEXT NOT NULL,
    category      TEXT NOT NULL,
    list_price    REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key     INTEGER PRIMARY KEY,   -- e.g. 20240305
    full_date    TEXT NOT NULL UNIQUE,
    year         INTEGER NOT NULL,
    quarter      INTEGER NOT NULL,
    month        INTEGER NOT NULL,
    month_name   TEXT NOT NULL,
    day_of_week  INTEGER NOT NULL,      -- 0 = Sunday
    is_weekend   INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_sales (
    sales_key    INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id     TEXT NOT NULL UNIQUE,
    customer_key INTEGER NOT NULL REFERENCES dim_customer(customer_key),
    product_key  INTEGER NOT NULL REFERENCES dim_product(product_key),
    date_key     INTEGER NOT NULL REFERENCES dim_date(date_key),
    quantity     INTEGER NOT NULL CHECK (quantity > 0),
    unit_price   REAL NOT NULL,
    line_total   REAL NOT NULL,
    status       TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_fact_customer ON fact_sales(customer_key);
CREATE INDEX IF NOT EXISTS ix_fact_product  ON fact_sales(product_key);
CREATE INDEX IF NOT EXISTS ix_fact_date     ON fact_sales(date_key);

-- Audit trail: one row per pipeline run.
CREATE TABLE IF NOT EXISTS etl_run_log (
    run_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at     TEXT NOT NULL,
    finished_at    TEXT,
    status         TEXT NOT NULL,       -- success / failed
    rows_extracted INTEGER,
    rows_rejected  INTEGER,
    rows_in_fact   INTEGER,
    message        TEXT
);
