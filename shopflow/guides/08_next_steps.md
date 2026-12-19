# Guide 08: Where to Go Next

You've built every core piece of a real pipeline. Here's how production systems extend each piece,
and **mini-projects** to keep growing.

## Upgrade paths for this project

| You built | Production equivalent | Try this |
|---|---|---|
| Run script by hand | **Scheduler/orchestrator**: cron, Airflow, Prefect, Dagster | Schedule it with cron (`0 2 * * *`), then recreate it as a Prefect flow |
| CSV files | APIs, databases, cloud storage (S3/GCS) | Pull data from a free public API instead of CSVs |
| SQLite | Postgres, then cloud warehouses (BigQuery, Snowflake, Redshift) | Run Postgres in Docker; change `connect()` and a few SQL dialect details |
| `02_transform.sql` | **dbt**: SQL models with tests and docs | Rebuild the transform as dbt models |
| Full reload each run | **Incremental loads** (only new/changed rows) | See project 1 below |
| `CREATE IF NOT EXISTS` | **Migrations** (Alembic, Flyway) | Use Alembic to add a column |
| Overwrite dimensions (SCD1) | **SCD Type 2** (keep history) | See project 2 below |
| CSV rejects | Dead-letter queues, alerting | Send yourself a Slack/email alert on failure |
| pandas | Polars, DuckDB, Spark (for big data) | Rewrite `clean.py` with DuckDB SQL |
| Local files | Parquet (columnar format) | Save cleaned data as Parquet; compare file size and read speed |

## Mini-projects (in suggested order)

1. **Incremental load.** Make `generate_data` write one file per day (`orders_2025-01-31.csv`).
   Track the last loaded date in a `pipeline_state` table and only process newer files.
2. **SCD Type 2 for customers.** When a customer's country changes, close the old row
   (`valid_to`) and insert a new one (`valid_from`, `is_current`). Facts then join to the
   version that was true *at order time*.
3. **Dockerise it.** Write a `Dockerfile`, so `docker run shopflow` does everything.
4. **Postgres version.** Same pipeline, `psycopg`/SQLAlchemy, `docker compose` for the DB.
5. **A dashboard.** Point Streamlit or Metabase at the warehouse.
6. **New domain, same skeleton.** Pick a dataset you care about (sports, finance, weather, your
   own spending) and rebuild the pipeline from scratch without looking at ShopFlow. When you can
   do that, you've learned it.

## Learning roadmap after this

1. Solid SQL (window functions, query plans/`EXPLAIN`, indexing)
2. Git + GitHub, put this project in your portfolio with a good README
3. Docker basics
4. One orchestrator (Airflow *or* Prefect/Dagster)
5. dbt
6. One cloud (AWS, GCP, or Azure): object storage + a warehouse
7. Streaming basics (Kafka concepts), Spark when data gets truly large

## Portfolio tip

Employers love a README that shows: the problem, an architecture diagram, how to run it, sample
output, and "what I'd do next". This project's README is your template.
