import pandas as pd

def load_data():
    customer = pd.read_csv("data/raw/customers.csv")
    orders = pd.read_csv("data/raw/orders.csv")
    products = pd.read_csv("data/raw/products.csv")
    return customer, orders, products

def exercise_one(customer_df):
    """1. Display all unique country names.
2. Count how frequently each country appears.
3. Find the country with the highest number of customers.
4. Find how many distinct countries exist."""
    print("-------------------------Customer Table-------------------------------\n")
    print(customer_df.head())
    unique_country = customer_df["country"].unique()
    frequent_count = customer_df["country"].value_counts()
    high_cust = frequent_count.idxmax()
    distict_count = customer_df["country"].nunique()

    print("unique country names\n", unique_country)
    print("\nfrequent appearance of country\n", frequent_count)
    print("\nhighest customer based on country\n", high_cust)
    print("\n distinct country\n", distict_count)


def exercise_two(orders_df):
    """
    Using orders.csv:
1. Find orders where quantity is greater than 2.
2. Find orders where quantity is exactly 1.
3. Find orders where quantity is negative.
4. Count orders where quantity is zero.
5. Display the minimum, maximum and average quantity.
    """
    print("\n-----------------------Orders Table----------------------------------\n")
    print(orders_df.head())
    quantity = orders_df["quantity"]
    highest_than_two = orders_df[quantity > 2]
    exact_one = orders_df[quantity == 1]
    negative_quantity = orders_df[quantity < 0]
    zero_order_count = orders_df[quantity == 0]
    min_quant = quantity.min()
    max_quant = quantity.max()
    avg_quant = quantity.mean()
    
    print("greater than 2 \n", highest_than_two)
    print("\n exactly 1 \n", exact_one)
    print("\n Negative \n", negative_quantity)
    print("\n quantity zero \n", len(zero_order_count))
    print(f"min: {min_quant} \nmax: {max_quant} \n average: {avg_quant}")
    


def exercise_three(products_df):
    """Check both datasets.
1. Count missing values in every column.
2. Find columns containing missing values.
3. Calculate the percentage of missing values per column.
4. Display only rows containing at least one missing value."""

    print("\n-----------------------Orders Table----------------------------------\n")
    print(products_df.head())
    missing_value = products_df.isnull().sum()
    col_missing_val = products_df.isnull().any(axis=0)
    ratio_missing_val_col = products_df.isnull().mean()
    least_missing_val = products_df.isnull().any(axis=1)
    rows_missing_val = products_df[least_missing_val]
    print("missing values in every column\n", missing_value)
    print("\ncolumn containing missing values\n", col_missing_val)
    print("\n percentage of missing values per column\n", ratio_missing_val_col*100)
    print("\n least one missing values in rows\n", rows_missing_val)
    
    
    
    
def main():
    customer_df, orders_df, products_df = load_data()
    
    exercise_one(customer_df)
    exercise_two(orders_df)
    exercise_three(products_df)
    
if __name__ == "__main__":
    main()