# ShopFlow: Your First Data Engineering Project

Build a complete, working **ETL pipeline + mini data warehouse** for a fictional online shop,
using only **Python (pandas)** and **SQL (SQLite)**. No servers, no cloud accounts, no Docker.

```
 messy CSVs ──► EXTRACT ──► CLEAN & VALIDATE ──► STAGING ──► WAREHOUSE ──► ANALYTICS
 (raw/)        (Python)     (pandas)             (SQL)       (star schema)  (SQL reports)
                               │                                  │
                               └─► rejected/ (bad rows + why)     └─► quality checks + run log
```

## What you'll learn

| Skill | Where |
|---|---|
| ETL thinking, raw -> staging -> warehouse layers | Guide 00 |
| Reading data safely, profiling | Guide 02 |
| Cleaning/validating with pandas, the "reject, don't delete" pattern | Guide 03 |
| Loading to a database, schema design, constraints | Guide 04 |
| Star schema, surrogate keys, upserts, **idempotency** | Guide 05 |
| Analytics SQL: JOINs, CTEs, window functions | Guide 06 |
| Data quality checks, logging, orchestration, testing | Guide 07 |
| Where to go next (Airflow, dbt, Postgres, cloud) | Guide 08 |
| Python + SQL pattern cheat sheet | Guide 09 |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m shopflow.generate_data   # 1. create messy source data
python -m shopflow.pipeline        # 2. run the pipeline
python -m shopflow.report          # 3. see the business answers
pytest                             # 4. run the tests
```

## How to use this project (important!)

Don't just run it. For each guide:

1. **Read** the concept section.
2. **Open** the code file it points to and read it line by line.
3. **Do the exercises** (they're the real learning; each one is small).
4. **Break something** on purpose and watch what happens.

A good pace is one guide per sitting, about 4-6 hours total spread over a week or two.

## Project layout

```
shopflow/
├── shopflow/
│   ├── config.py          paths
│   ├── generate_data.py   fake messy source data
│   ├── extract.py         read CSVs + profile
│   ├── clean.py           pandas cleaning/validation
│   ├── load.py            write to SQLite, run SQL files
│   ├── quality.py         post-load data quality checks
│   ├── pipeline.py        orchestrates all steps + logging
│   └── report.py          runs analytics queries
├── sql/
│   ├── 01_schema.sql      star schema DDL
│   ├── 02_transform.sql   staging -> warehouse (upserts)
│   └── analytics/         6 business questions in SQL
├── tests/                 pytest unit + pipeline tests
└── guides/                the tutorials (start at 00)
```
