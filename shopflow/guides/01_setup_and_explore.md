# Guide 01: Setup and Meet the Dirty Data

**Goal:** get the project running and *see* the mess before fixing it.

## 1. Environment

```bash
cd shopflow
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Why a virtual environment?** It keeps this project's libraries separate from everything else on
your machine. Every real project does this.

## 2. Generate the source data

```bash
python -m shopflow.generate_data
```

You get `data/raw/customers.csv`, `products.csv`, `orders.csv`.
(`python -m package.module` runs a module *inside* the package, which keeps imports like
`from shopflow import config` working.)

Open `shopflow/generate_data.py` and notice:
- `random.Random(seed)`: seeded, so **everyone gets identical data**. Reproducibility matters in
  data work.
- The "dirt" is added on purpose with `if r < 0.05:` style branches.

## 3. Explore it yourself

Create a scratch file `explore.py` (or use a notebook):

```python
import pandas as pd

orders = pd.read_csv("data/raw/orders.csv")
print(orders.head())
print(orders.dtypes)             # notice: unit_price may be object, not float. Why?
print(orders["status"].value_counts())
print(orders["order_date"].str.len().value_counts())
print(orders[orders.duplicated(keep=False)].head())
```

## Exercises

1. How many distinct spellings of the country appear in `customers.csv`? (`value_counts()`)
2. Find every order with `quantity <= 0`. How many?
3. Find orders whose `customer_id` is **not** in customers. (Hint: `~orders.customer_id.isin(...)`)
4. Write down, in plain English, **five rules** the data should obey. These become your cleaning
   rules in Guide 03.

## Checkpoint

You can explain why we can't just load these CSVs straight into a database and start reporting.
