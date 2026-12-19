"""Step 3: TRANSFORM (part 1). Clean + validate with pandas.

Pattern used everywhere here: instead of silently dropping bad rows we
SPLIT them off with a reason. Good rows continue; bad rows go to a
"rejected" file you can inspect. Nothing disappears without a trace.
"""
from __future__ import annotations

import pandas as pd

COUNTRY_MAP = {
    "united states": "United States", "usa": "United States", "us": "United States",
    "united kingdom": "United Kingdom", "uk": "United Kingdom",
    "canada": "Canada", "germany": "Germany", "india": "India",
    "nepal": "Nepal", "australia": "Australia",
}
VALID_STATUSES = {"completed", "returned", "cancelled", "pending"}


# ---------- small reusable helpers ----------------------------------------
def _strip_all(df: pd.DataFrame) -> pd.DataFrame:
    """Trim whitespace in every column; turn empty strings into real nulls."""
    out = df.copy()
    for col in out.columns:
        s = out[col].astype("string").str.strip()
        out[col] = s.mask(s == "")
    return out


def _split(df: pd.DataFrame, bad_mask: pd.Series, reason: str, rejects: list):
    """Move rows where bad_mask is True into `rejects`; return the good rows."""
    bad_mask = bad_mask.fillna(True).astype(bool)
    if bad_mask.any():
        rejects.append(df[bad_mask].assign(reject_reason=reason))
    return df[~bad_mask]


def parse_dates(s: pd.Series) -> pd.Series:
    """Accept both 2024-03-05 and 2024/03/05. Anything else becomes NaT."""
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    slash = pd.to_datetime(s, format="%Y/%m/%d", errors="coerce")
    return iso.fillna(slash)


def _finish(clean: pd.DataFrame, rejects: list):
    clean = clean.reset_index(drop=True)
    if rejects:
        rejected = pd.concat(rejects, ignore_index=True)
    else:
        rejected = pd.DataFrame(columns=[*clean.columns, "reject_reason"])
    return clean, rejected


# ---------- one function per table ----------------------------------------
def clean_customers(df: pd.DataFrame):
    rejects: list = []
    d = _strip_all(df)
    d["customer_id"] = d["customer_id"].str.upper()

    d = _split(d, d["customer_id"].isna(), "missing_customer_id", rejects)
    d = _split(d, d.duplicated("customer_id", keep="first"), "duplicate_customer_id", rejects)

    d["customer_name"] = d["customer_name"].str.title()
    d = _split(d, d["customer_name"].isna(), "missing_name", rejects)

    d["email"] = d["email"].str.lower()
    d["country"] = d["country"].str.lower().map(COUNTRY_MAP)
    d = _split(d, d["country"].isna(), "unknown_country", rejects)

    d["signup_date"] = parse_dates(d["signup_date"]).dt.strftime("%Y-%m-%d")
    return _finish(d, rejects)


def clean_products(df: pd.DataFrame):
    rejects: list = []
    d = _strip_all(df)
    d["product_id"] = d["product_id"].str.upper()
    d = _split(d, d["product_id"].isna(), "missing_product_id", rejects)
    d = _split(d, d.duplicated("product_id", keep="first"), "duplicate_product_id", rejects)

    d["category"] = d["category"].str.lower()
    d["unit_price"] = pd.to_numeric(d["unit_price"], errors="coerce")
    d = _split(d, d["unit_price"].isna() | (d["unit_price"] <= 0), "bad_price", rejects)
    return _finish(d, rejects)


def clean_orders(df: pd.DataFrame, valid_customers: set, valid_products: set):
    rejects: list = []
    d = _strip_all(df)
    d["order_id"] = d["order_id"].str.upper()
    d["customer_id"] = d["customer_id"].str.upper()
    d["product_id"] = d["product_id"].str.upper()

    d = _split(d, d.duplicated("order_id", keep="first"), "duplicate_order_id", rejects)

    d["quantity"] = pd.to_numeric(d["quantity"], errors="coerce")
    d = _split(d, d["quantity"].isna() | (d["quantity"] <= 0), "bad_quantity", rejects)

    d["unit_price"] = pd.to_numeric(d["unit_price"], errors="coerce")
    d = _split(d, d["unit_price"].isna() | (d["unit_price"] <= 0), "bad_price", rejects)

    parsed = parse_dates(d["order_date"])
    d = d.assign(order_date=parsed)
    d = _split(d, d["order_date"].isna(), "bad_date", rejects)

    d["status"] = d["status"].str.lower()
    d = _split(d, ~d["status"].isin(VALID_STATUSES), "bad_status", rejects)

    d = _split(d, ~d["customer_id"].isin(valid_customers), "unknown_customer", rejects)
    d = _split(d, ~d["product_id"].isin(valid_products), "unknown_product", rejects)

    d = d.assign(quantity=d["quantity"].astype("int64"),
                 order_date=d["order_date"].dt.strftime("%Y-%m-%d"))
    return _finish(d, rejects)
