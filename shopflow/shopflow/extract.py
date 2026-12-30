"""Step 2: EXTRACT. Read raw files into DataFrames, changing nothing.

Golden rule: read everything as TEXT (dtype=str). Let pandas guess types
and it will silently turn "C0001"-style IDs or messy numbers into
surprises. We convert types deliberately in the clean step.
"""
from pathlib import Path

import pandas as pd

from shopflow import config


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def extract_all(raw_dir: Path = config.RAW_DIR) -> dict[str, pd.DataFrame]:
    return {name: read_csv(raw_dir / f"{name}.csv")
            for name in ("customers", "products", "orders")}


def profile(df: pd.DataFrame, name: str = "table") -> None:
    """Quick look at a table: size, blanks, duplicates. Use it a lot."""
    print(f"\n=== {name}: {len(df)} rows, {df.shape[1]} columns ===")
    blanks = (df == "").sum()
    print("blank values per column:")
    print(blanks[blanks > 0].to_string() or "  none")
    print("fully duplicated rows:", df.duplicated().sum())
    print("Unique values: ", df.nunique())
    
