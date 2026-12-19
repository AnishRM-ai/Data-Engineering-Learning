# Guide 00: The Big Picture

## What does a data engineer actually do?

Businesses generate data in many places (websites, apps, payment systems). It is messy, scattered,
and not shaped for answering questions. A data engineer builds **pipelines** that reliably move
that data and turn it into trustworthy tables that analysts and dashboards can use.

Three words you'll see constantly:

- **ETL**: *Extract* (read from source), *Transform* (clean/reshape), *Load* (write to destination).
- **ELT**: Load raw data first, transform inside the warehouse with SQL. (Our project is a hybrid:
  light cleaning in Python, heavy modelling in SQL.)
- **Pipeline**: the automated, repeatable chain of those steps.

## The scenario

ShopFlow is an online shop. Every night the website exports three CSV files:
`customers.csv`, `products.csv`, `orders.csv`. They contain real-world problems:

| Problem | Example |
|---|---|
| Inconsistent text | `USA`, `usa`, ` United States `, `US` |
| Duplicates | same order exported twice |
| Missing values | blank emails, blank prices |
| Impossible values | quantity of `-3` |
| Mixed date formats | `2024-03-05` and `2024/03/05` and `not-a-date` |
| Broken references | order for customer `C9999` who doesn't exist |

**Your job:** build a pipeline that produces a clean warehouse and answers
*"How is the business doing?"*

## The layers (memorise this)

```
raw/        exactly what arrived. Never modify.
staging     cleaned, typed copy in the database. Disposable; rebuilt every run.
warehouse   modelled for analysis: fact + dimension tables (star schema). Permanent.
analytics   queries/reports on top of the warehouse.
```

Why layers? If something breaks, you can always rebuild upward from raw. Each layer has one job.

## Three principles this project drills

1. **Idempotency**: running the pipeline twice must give the same result as running it once.
2. **Never silently lose data**: bad rows go to `rejected/` with a reason.
3. **Trust but verify**: automated checks after every load.

## Your mission checklist

- [ ] 01 Setup and look at the dirty data
- [ ] 02 Extract + profile
- [ ] 03 Clean + validate
- [ ] 04 Load to staging
- [ ] 05 Model the warehouse
- [ ] 06 Answer business questions
- [ ] 07 Quality, logging, tests
