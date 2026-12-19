"""Step 5: ANALYZE. Run the SQL files in sql/analytics/ and print results.

Run all:   python -m shopflow.report
Run one:   python -m shopflow.report 02
"""
import sys

import pandas as pd

from shopflow import config
from shopflow.load import connect, query_df


def main(prefix: str | None = None) -> None:
    pd.set_option("display.width", 120)
    conn = connect()
    files = sorted((config.SQL_DIR / "analytics").glob("*.sql"))
    for f in files:
        if prefix and not f.name.startswith(prefix):
            continue
        sql = f.read_text()
        print(f"\n### {f.name}\n{sql.splitlines()[0]}")
        print(query_df(conn, sql).to_string(index=False))
    conn.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
