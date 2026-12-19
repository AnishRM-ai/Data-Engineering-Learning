import pandas as pd

from shopflow.clean import clean_customers, clean_orders, parse_dates


def df(rows):
    return pd.DataFrame(rows, dtype=str)


def test_parse_dates_accepts_both_formats():
    out = parse_dates(pd.Series(["2024-03-05", "2024/03/05", "nope"]))
    assert out.iloc[0] == out.iloc[1]
    assert pd.isna(out.iloc[2])


def test_customers_country_and_dedupe():
    raw = df([
        {"customer_id": "c1", "customer_name": "ann lee ", "email": "A@X.COM",
         "country": "usa", "signup_date": "2024-01-01"},
        {"customer_id": "C1", "customer_name": "Ann Lee", "email": "",
         "country": "US", "signup_date": "2024-01-01"},
    ])
    clean, rejected = clean_customers(raw)
    assert len(clean) == 1
    assert clean.loc[0, "country"] == "United States"
    assert clean.loc[0, "email"] == "a@x.com"
    assert list(rejected["reject_reason"]) == ["duplicate_customer_id"]


def test_orders_rejection_reasons():
    base = {"order_id": "O1", "customer_id": "C1", "product_id": "P1",
            "quantity": "1", "unit_price": "10", "order_date": "2024-01-01",
            "status": "Completed "}
    raw = df([
        base,
        {**base, "order_id": "O2", "quantity": "-1"},
        {**base, "order_id": "O3", "order_date": "garbage"},
        {**base, "order_id": "O4", "customer_id": "C9"},
        {**base, "order_id": "O5", "status": "weird"},
    ])
    clean, rejected = clean_orders(raw, {"C1"}, {"P1"})
    assert list(clean["order_id"]) == ["O1"]
    assert clean.loc[0, "status"] == "completed"
    assert set(rejected["reject_reason"]) == {
        "bad_quantity", "bad_date", "unknown_customer", "bad_status"}
