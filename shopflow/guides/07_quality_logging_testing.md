# Guide 07: Data Quality, Logging, Orchestration and Testing

**Goal:** make the pipeline something you could trust at 3 a.m. while you're asleep.

Code: `shopflow/quality.py`, `shopflow/pipeline.py`, `tests/`

## 1. Orchestration = one clear entry point

`pipeline.run()` calls every step in order. Read it top to bottom; it should read like a recipe:

```
extract -> clean -> write rejects -> load staging -> SQL transform -> quality checks -> log
```

Notice `run()` takes `raw_dir`, `db_path`, `rejected_dir` as *parameters* with defaults. That lets
tests point it at a temp folder instead of your real data. (**Design for testability.**)

## 2. Data quality checks

`quality.py` holds a dictionary of `name -> SQL`. Each query counts **bad rows** and must be 0:

```python
"no orphan customer keys":
    "SELECT COUNT(*) FROM fact_sales f LEFT JOIN dim_customer c USING (customer_key) "
    "WHERE c.customer_key IS NULL"
```

If any check fails, `DataQualityError` is raised and the run is marked failed. The anti-join
pattern (`LEFT JOIN ... WHERE right.key IS NULL`) finds "rows with no match" and is worth
memorising.

## 3. Logging, not `print`

```python
log.info("customers kept=%d rejected=%d", ...)
```
Logs have timestamps and levels (`INFO`, `WARNING`, `ERROR`), and can later be sent to files or
monitoring tools. Use `log.exception(...)` inside `except` blocks to capture the full traceback.

## 4. The audit table

Every run writes a row to `etl_run_log`: when it ran, success or failure, how many rows came in,
were rejected, and landed. Query it:

```sql
SELECT * FROM etl_run_log ORDER BY run_id DESC;
```

A year from now, "did last Tuesday's load work?" is a 2-second question.

## 5. try / except / finally

```python
try:       ...do the work...
except Exception as exc:  ...record failure, then `raise`...
finally:   conn.close()    # runs no matter what
```
Re-raising (`raise`) is important: a failure must *stay* a failure so schedulers can alert you.

## 6. Testing the whole pipeline

`tests/test_pipeline.py` generates a small dataset into a temp folder, runs the pipeline **twice**,
and asserts the counts don't change. That one test protects the idempotency promise forever.

```bash
pytest -v
```

## Exercises

1. **Add a check:** "no orders dated in the future" (`full_date > date('now')`). Run it.
2. **Make a check fail on purpose:** temporarily `UPDATE fact_sales SET line_total = 0 WHERE sales_key = 1`
   then run only `run_checks(conn)` in a Python shell. Read the error.
3. Add a **reject-rate alarm**: if more than 10% of orders are rejected, `log.warning(...)`;
   if more than 30%, raise an exception. (Real pipelines do exactly this.)
4. Add a CLI flag using `argparse`: `python -m shopflow.pipeline --raw-dir some/other/folder`.
5. Write a new test: a pipeline run with an **empty** orders file should fail cleanly (or succeed with
   0 rows; decide which is correct, and make the code + test agree).
6. **Stretch:** write the run log to a file as well using `logging.FileHandler`.

## Checkpoint

You can explain what idempotency, an audit log, and a data quality check each protect against.
