import pandas as pd

orders = pd.read_csv("data/raw/orders.csv")
customers = pd.read_csv("data/raw/customers.csv")


print(customers.head())
print(customers.dtypes)

print("distinct spellings of country\n",customers["country"].nunique())

invalid_orders = orders[orders["quantity"] <= 0 ]
print("Invalid orders: ", len(invalid_orders))

orphan_orders = orders[
    ~orders["customer_id"].isin(customers["customer_id"])
]
print("orders whose customer id is not in customer table. \n", orphan_orders)

print("===== DATA QUALITY CHECK =====")

print("Total orders:", len(orders))

print("Minimum quantity:", orders["quantity"].min())

print("Maximum quantity:", orders["quantity"].max())

print("Invalid quantities:", (orders["quantity"] <= 0).sum())

print("Total orphan orders:", len(orphan_orders))

print("Unique orphan customer IDs:", orphan_orders["customer_id"].nunique())

# Investigate invalid quantities
print(invalid_orders["quantity"].value_counts())

# Investigate invalid order statuses
print(invalid_orders["status"].value_counts())

# Investigate orphan customer IDs
print(orphan_orders["customer_id"].value_counts())

audit_summary = {
    "total_orders": len(orders),
    "distinct_countries": customers["country"].nunique(),
    "invalid_quantities": len(invalid_orders),
    "orphan_orders": len(orphan_orders),
    "unique_orphan_customers": orphan_orders["customer_id"].nunique()
}

for check, result in audit_summary.items():
    print(f"{check}: {result}")