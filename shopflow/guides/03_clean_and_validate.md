# Guide 03: Clean and Validate with pandas

**Goal:** turn messy rows into trustworthy rows, **without silently deleting anything**.

Code: `shopflow/clean.py`, `tests/test_clean.py`

## The core pattern: split, don't drop

Beginners write `df = df[df.quantity > 0]` and move on. Rows vanish and nobody knows why.
Our helper instead *splits* data into good and bad:

```python
def _split(df, bad_mask, reason, rejects):
    if bad_mask.any():
        rejects.append(df[bad_mask].assign(reject_reason=reason))
    return df[~bad_mask]
```

Usage: each rule is **one line** and has a **name**:

```python
d = _split(d, d["quantity"].isna() | (d["quantity"] <= 0), "bad_quantity", rejects)
```

At the end the rejects are written to `data/rejected/*.csv` so a human (or a later process) can
review and fix upstream. Run the pipeline and open `orders_rejected.csv`:

| reject_reason | count |
|---|---|
| duplicate_order_id | 40 |
| bad_quantity | 28 |
| bad_price | 26 |
| unknown_customer | 16 |
| bad_date | 14 |

## Cleaning toolbox (all used in clean.py)

| Task | Code |
|---|---|
| Trim whitespace | `s.str.strip()` |
| Blank -> null | `s.mask(s == "")` |
| Normalise case | `s.str.upper()`, `.str.lower()`, `.str.title()` |
| Standardise categories | `s.str.lower().map(COUNTRY_MAP)` (unmapped become null, which we then reject) |
| Convert numbers safely | `pd.to_numeric(s, errors="coerce")` (bad -> NaN) |
| Parse dates | `pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")` |
| Try a second date format | `iso.fillna(slash)`: use parse #2 only where #1 failed |
| Find duplicates | `df.duplicated("order_id", keep="first")` |
| Foreign-key check | `~df.customer_id.isin(valid_customers)` |

## Order of rules matters

Look at `clean_orders`: we dedupe first, then check quantities, prices, dates, status, and
finally foreign keys. Customers are cleaned *before* orders, because orders are validated against
the *clean* customer list. Dependencies decide the order.

## Testing your cleaning logic

Open `tests/test_clean.py`. Each test builds a tiny DataFrame by hand and asserts what comes out.
This is how you trust your rules without eyeballing 2,000 rows:

```bash
pytest tests/test_clean.py -v
```

## Exercises

1. **Add a rule:** reject orders with `quantity > 100` (reason `"suspicious_quantity"`). Add a test
   for it *first* (watch it fail), then make it pass. This is test-driven development.
2. **Add a rule:** reject customers whose email is non-empty but has no `@`
   (reason `"invalid_email"`). Hint: `d["email"].notna() & ~d["email"].str.contains("@", na=False)`
3. Add a new country spelling, `"U.S.A."`, to the generator and make the cleaner handle it.
4. **Stretch:** the date parser can't handle `03/05/2024`. Why is that format dangerous (is it
   March 5 or May 3?) and why is *rejecting* it the right call?

## Checkpoint

You can explain why `_split` is better than `df.dropna()` / `df[df.x > 0]`, and you can add a new
validation rule with a test in under 5 minutes.
