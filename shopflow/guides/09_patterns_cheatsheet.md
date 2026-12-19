# Guide 09: Python + SQL Pattern Cheat Sheet

Since you're relearning through patterns, here are the ones this project uses most. Each links to
where you'll find it.

## Python patterns

| Pattern | Example | Seen in |
|---|---|---|
| Paths with `pathlib` | `Path(__file__).resolve().parent.parent` | config.py |
| Pure function: input -> output, no side effects | `clean_orders(df, ...) -> (clean, rejected)` | clean.py |
| Return multiple values (tuple) | `clean, rejected = clean_customers(df)` | pipeline.py |
| Comprehension | `{n: read_csv(...) for n in names}` | extract.py |
| Set for fast membership | `valid = set(customers["customer_id"])`; `x in valid` | pipeline.py |
| Dependency injection (pass things in) | `run(raw_dir, db_path)` | pipeline.py |
| try / except / finally | record failure, re-raise, always close | pipeline.py |
| Constants in UPPER_CASE | `VALID_STATUSES`, `COUNTRY_MAP` | clean.py |
| Config in one place | `config.py` | everywhere |
| Logging over print | `log.info("...%d", n)` | pipeline.py |
| `if __name__ == "__main__":` | make a module runnable | most files |

## pandas patterns

| Goal | Code |
|---|---|
| Boolean filter | `df[df.qty > 0]` and inverse `df[~mask]` |
| Combine conditions | `(a) & (b)`, `(a) \| (b)` (parentheses required) |
| New/changed column without mutating | `df.assign(total=df.qty * df.price)` |
| Group + aggregate | `df.groupby("country").agg(orders=("order_id", "count"), revenue=("total", "sum"))` |
| Join | `orders.merge(customers, on="customer_id", how="left")` |
| Value counts | `df["status"].value_counts(dropna=False)` |
| Write to SQL | `df.to_sql(name, conn, if_exists="replace", index=False)` |
| Read from SQL | `pd.read_sql_query(sql, conn)` |

## SQL patterns

| Pattern | Example |
|---|---|
| Anti-join (rows with no match) | `FROM a LEFT JOIN b USING (k) WHERE b.k IS NULL` |
| De-duplicate keeping one | `ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated DESC) = 1` |
| Top-N per group | `ROW_NUMBER() OVER (PARTITION BY grp ORDER BY metric DESC)` then filter in outer query |
| Running total | `SUM(x) OVER (ORDER BY d)` |
| % of total | `100.0 * x / SUM(x) OVER ()` |
| Previous row | `LAG(x) OVER (ORDER BY d)` |
| Conditional count | `SUM(CASE WHEN cond THEN 1 ELSE 0 END)` |
| Named step | `WITH step1 AS (...), step2 AS (...) SELECT ...` |
| Upsert | `INSERT ... ON CONFLICT(key) DO UPDATE SET col = excluded.col` |
| Safe division | `x * 1.0 / NULLIF(y, 0)` |
| Null default | `COALESCE(x, 0)` |

## Data engineering patterns

| Pattern | One-line reason |
|---|---|
| raw -> staging -> warehouse layers | Always able to rebuild upward from untouched raw data |
| Reject with reason, don't drop | Nothing disappears without a trace |
| Idempotent loads (upserts) | Re-runs are safe |
| Surrogate keys | Decouple from source-system IDs |
| Post-load quality checks | Finished is not the same as correct |
| Audit/run log table | You can answer "what happened last night?" |
| Parameterise paths for tests | Test on tiny temp data, not production |
