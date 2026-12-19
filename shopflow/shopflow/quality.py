"""Step 6: DATA QUALITY. Automated checks that run AFTER loading.

A pipeline that finishes isn't the same as a pipeline that's correct.
Each check is a SQL query that should return 0 "bad" rows.
"""
import sqlite3

CHECKS = {
    "fact table is not empty":
        "SELECT CASE WHEN COUNT(*) > 0 THEN 0 ELSE 1 END FROM fact_sales",
    "no orphan customer keys":
        "SELECT COUNT(*) FROM fact_sales f LEFT JOIN dim_customer c USING (customer_key) "
        "WHERE c.customer_key IS NULL",
    "no orphan product keys":
        "SELECT COUNT(*) FROM fact_sales f LEFT JOIN dim_product p USING (product_key) "
        "WHERE p.product_key IS NULL",
    "no orphan date keys":
        "SELECT COUNT(*) FROM fact_sales f LEFT JOIN dim_date d USING (date_key) "
        "WHERE d.date_key IS NULL",
    "no negative line totals":
        "SELECT COUNT(*) FROM fact_sales WHERE line_total <= 0",
    "line_total = quantity * unit_price":
        "SELECT COUNT(*) FROM fact_sales "
        "WHERE ABS(line_total - quantity * unit_price) > 0.01",
    "every staged order reached the fact table":
        "SELECT COUNT(*) FROM stg_orders WHERE order_id NOT IN (SELECT order_id FROM fact_sales)",
}


class DataQualityError(Exception):
    pass


def run_checks(conn: sqlite3.Connection) -> list[tuple[str, bool, int]]:
    results = []
    for name, sql in CHECKS.items():
        bad_rows = conn.execute(sql).fetchone()[0]
        results.append((name, bad_rows == 0, bad_rows))
    failed = [r for r in results if not r[1]]
    if failed:
        names = ", ".join(r[0] for r in failed)
        raise DataQualityError(f"Data quality checks failed: {names}")
    return results
