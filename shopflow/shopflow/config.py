"""Central place for paths, so no other file hard-codes them."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT / "data" / "raw"            # messy CSVs land here
REJECTED_DIR = ROOT / "data" / "rejected"  # rows that failed validation
DB_PATH = ROOT / "data" / "warehouse.db"   # our mini data warehouse
SQL_DIR = ROOT / "sql"
