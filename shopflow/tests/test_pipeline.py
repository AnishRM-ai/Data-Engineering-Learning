import sqlite3

from shopflow import config
from shopflow.generate_data import generate
from shopflow.pipeline import run


def _counts(db):
    conn = sqlite3.connect(db)
    out = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
           for t in ("dim_customer", "dim_product", "dim_date", "fact_sales")}
    conn.close()
    return out


def test_pipeline_is_idempotent(tmp_path):
    raw, db, rej = tmp_path / "raw", tmp_path / "w.db", tmp_path / "rej"
    generate(raw_dir=raw, n_customers=50, n_orders=300)
    first = run(raw, db, rej)
    counts_1 = _counts(db)
    second = run(raw, db, rej)          # run AGAIN on the same data
    counts_2 = _counts(db)

    assert first["fact_rows"] > 0
    assert counts_1 == counts_2         # no duplicates created
    assert second["fact_rows"] == first["fact_rows"]


def test_run_is_logged(tmp_path):
    raw, db, rej = tmp_path / "raw", tmp_path / "w.db", tmp_path / "rej"
    generate(raw_dir=raw, n_customers=30, n_orders=100)
    run(raw, db, rej)
    conn = sqlite3.connect(db)
    status = conn.execute("SELECT status FROM etl_run_log").fetchone()[0]
    assert status == "success"
