"""Step 7: ORCHESTRATE. Wire every step together.

Run:  python -m shopflow.pipeline
"""
import logging
from datetime import datetime
from pathlib import Path

from shopflow import config
from shopflow.clean import clean_customers, clean_orders, clean_products
from shopflow.extract import extract_all
from shopflow.load import connect, load_staging, run_sql_file
from shopflow.quality import run_checks

log = logging.getLogger("shopflow")


def run(raw_dir: Path = config.RAW_DIR,
        db_path: Path = config.DB_PATH,
        rejected_dir: Path = config.REJECTED_DIR) -> dict:
    started = datetime.now().isoformat(timespec="seconds")
    conn = connect(db_path)
    run_sql_file(conn, config.SQL_DIR / "01_schema.sql")
    cur = conn.execute(
        "INSERT INTO etl_run_log (started_at, status) VALUES (?, 'running')", (started,))
    run_id = cur.lastrowid
    conn.commit()

    try:
        # --- EXTRACT
        log.info("Extracting raw files from %s", raw_dir)
        raw = extract_all(raw_dir)
        rows_in = sum(len(df) for df in raw.values())

        # --- TRANSFORM (pandas)
        customers, rej_c = clean_customers(raw["customers"])
        products, rej_p = clean_products(raw["products"])
        orders, rej_o = clean_orders(
            raw["orders"],
            valid_customers=set(customers["customer_id"]),
            valid_products=set(products["product_id"]),
        )
        rejected_dir.mkdir(parents=True, exist_ok=True)
        for name, rej in (("customers", rej_c), ("products", rej_p), ("orders", rej_o)):
            rej.to_csv(rejected_dir / f"{name}_rejected.csv", index=False)
            log.info("%-9s kept=%-5d rejected=%d", name,
                     len({"customers": customers, "products": products, "orders": orders}[name]),
                     len(rej))
        rows_rejected = len(rej_c) + len(rej_p) + len(rej_o)

        # --- LOAD (staging, then SQL transform into the warehouse)
        load_staging(conn, "stg_customers", customers)
        load_staging(conn, "stg_products", products)
        load_staging(conn, "stg_orders", orders)
        run_sql_file(conn, config.SQL_DIR / "02_transform.sql")

        # --- VALIDATE
        for name, ok, bad in run_checks(conn):
            log.info("check %-45s %s", name, "PASS" if ok else f"FAIL ({bad})")

        rows_fact = conn.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]
        conn.execute(
            "UPDATE etl_run_log SET finished_at=?, status='success', rows_extracted=?, "
            "rows_rejected=?, rows_in_fact=? WHERE run_id=?",
            (datetime.now().isoformat(timespec="seconds"), rows_in, rows_rejected, rows_fact, run_id))
        conn.commit()
        log.info("Done: %d extracted, %d rejected, %d in fact_sales",
                 rows_in, rows_rejected, rows_fact)
        return {"extracted": rows_in, "rejected": rows_rejected, "fact_rows": rows_fact}

    except Exception as exc:
        conn.execute(
            "UPDATE etl_run_log SET finished_at=?, status='failed', message=? WHERE run_id=?",
            (datetime.now().isoformat(timespec="seconds"), str(exc), run_id))
        conn.commit()
        log.exception("Pipeline failed")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s | %(levelname)-7s | %(message)s",
                        datefmt="%H:%M:%S")
    run()
