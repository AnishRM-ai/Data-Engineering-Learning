"""Step 1: create realistic, MESSY source data.

Real data is never clean. This script fakes the CSV exports a shop's
website might give you, then deliberately breaks some rows so that your
pipeline has real problems to solve.

Run:  python -m shopflow.generate_data
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from shopflow import config

COUNTRY_VARIANTS = {
    "United States": ["United States", "USA", "usa", "US", " United States "],
    "United Kingdom": ["United Kingdom", "UK", "uk"],
    "Canada": ["Canada", "canada"],
    "Germany": ["Germany", "GERMANY"],
    "India": ["India"],
    "Nepal": ["Nepal"],
    "Australia": ["Australia"],
}

FIRST = ["Aarav", "Maya", "Liam", "Sofia", "Noah", "Emma", "Arjun", "Olivia",
         "Lucas", "Mia", "Sita", "Ethan", "Priya", "Jack", "Zoe", "Omar"]
LAST = ["Sharma", "Smith", "Khan", "Garcia", "Brown", "Patel", "Lee",
        "Mueller", "Thapa", "Wilson", "Singh", "Taylor", "O'Neil", "Adams"]

PRODUCTS = [
    ("Wireless Mouse", "electronics", 24.99), ("USB-C Hub", "electronics", 39.50),
    ("Mechanical Keyboard", "electronics", 89.00), ("Noise Cancelling Headphones", "electronics", 149.00),
    ("Running Shoes", "sports", 79.95), ("Yoga Mat", "sports", 22.00),
    ("Water Bottle", "sports", 14.50), ("Dumbbell Set", "sports", 64.00),
    ("Desk Lamp", "home", 31.25), ("Coffee Maker", "home", 58.00),
    ("Throw Blanket", "home", 27.80), ("Cutting Board", "home", 18.40),
    ("Python Cookbook", "books", 44.00), ("SQL Handbook", "books", 36.50),
    ("Data Engineering Primer", "books", 52.00), ("Notebook 3-Pack", "books", 9.99),
]


def generate(raw_dir: Path = config.RAW_DIR, n_customers: int = 200,
             n_orders: int = 2000, seed: int = 42) -> None:
    rng = random.Random(seed)  # seed => same data every run (reproducible!)
    raw_dir.mkdir(parents=True, exist_ok=True)

    # ---- customers -------------------------------------------------------
    customers = []
    for i in range(1, n_customers + 1):
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        canonical = rng.choice(list(COUNTRY_VARIANTS))
        signup = date(2023, 1, 1) + timedelta(days=rng.randint(0, 700))
        customers.append({
            "customer_id": f"C{i:04d}",
            "customer_name": name if rng.random() > 0.03 else name.upper() + "  ",
            "email": f"{name.lower().replace(' ', '.').replace(chr(39), '')}{i}@example.com"
                     if rng.random() > 0.05 else "",          # 5% missing email
            "country": rng.choice(COUNTRY_VARIANTS[canonical]),
            "signup_date": signup.isoformat(),
        })
    customers += rng.sample(customers, 6)  # 6 duplicate rows
    rng.shuffle(customers)

    # ---- products --------------------------------------------------------
    products = [
        {"product_id": f"P{i:03d}", "product_name": n, "category": c, "unit_price": p}
        for i, (n, c, p) in enumerate(PRODUCTS, start=1)
    ]

    # ---- orders ----------------------------------------------------------
    statuses = ["completed"] * 8 + ["returned", "cancelled", "pending"]
    orders = []
    for i in range(1, n_orders + 1):
        prod = rng.choice(products)
        d = date(2024, 1, 1) + timedelta(days=rng.randint(0, 540))
        row = {
            "order_id": f"O{i:05d}",
            "customer_id": f"C{rng.randint(1, n_customers):04d}",
            "product_id": prod["product_id"],
            "quantity": rng.choice([1, 1, 1, 2, 2, 3, 4]),
            "unit_price": prod["unit_price"],
            "order_date": d.isoformat(),
            "status": rng.choice(statuses),
        }
        r = rng.random()
        if r < 0.05:   row["order_date"] = d.strftime("%Y/%m/%d")  # other date format
        elif r < 0.06: row["order_date"] = "not-a-date"            # garbage date
        elif r < 0.075: row["quantity"] = rng.choice([0, -1, -3])  # impossible qty
        elif r < 0.085: row["unit_price"] = ""                     # missing price
        elif r < 0.095: row["customer_id"] = "C9999"               # orphan customer
        if rng.random() < 0.10:
            row["status"] = rng.choice([" Completed", "COMPLETED", "Returned "])
        orders.append(row)
    orders += rng.sample(orders, 40)  # 40 exact duplicate rows
    rng.shuffle(orders)

    pd.DataFrame(customers).to_csv(raw_dir / "customers.csv", index=False)
    pd.DataFrame(products).to_csv(raw_dir / "products.csv", index=False)
    pd.DataFrame(orders).to_csv(raw_dir / "orders.csv", index=False)
    print(f"Wrote customers({len(customers)}), products({len(products)}), "
          f"orders({len(orders)}) to {raw_dir}")


if __name__ == "__main__":
    generate()
