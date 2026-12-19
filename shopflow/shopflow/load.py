"""Step 4: LOAD. Put DataFrames into SQLite staging tables, then run SQL."""
import sqlite3
from pathlib import Path

import pandas as pd

from shopflow import config


def connect(db_path: Path = config.DB_PATH) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")  # make SQLite enforce FOREIGN KEYs
    return conn


def load_staging(conn: sqlite3.Connection, name: str, df: pd.DataFrame) -> None:
    """Staging tables are throw-away: replaced fully on every run."""
    df = df.astype(object).where(df.notna(), None)  # real NULLs, not <NA>
    df.to_sql(name, conn, if_exists="replace", index=False)


def run_sql_file(conn: sqlite3.Connection, path: Path) -> None:
    conn.executescript(Path(path).read_text())


def query_df(conn: sqlite3.Connection, sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn)
