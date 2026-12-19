# Guide 02: Extract and Profile

**Goal:** read raw data safely, and learn to *profile* a table before touching it.

Code: `shopflow/extract.py`

## Concept: read everything as text

```python
pd.read_csv(path, dtype=str, keep_default_na=False)
```

- `dtype=str`: if pandas guesses types, a column with one bad value (`"N/A"` in a price column)
  silently becomes text, or `"007"` becomes `7`. Reading as text means **nothing is lost or
  guessed**. We convert types ourselves, on purpose, in the clean step.
- `keep_default_na=False`: keeps empty cells as `""` instead of auto-converting some strings
  (like `"NA"`, a real country code!) to NaN.

**Pattern: Extract does not transform.** It only reads. Keeping steps single-purpose makes bugs
easy to locate.

## Concept: profiling

Before cleaning anything, measure the mess. `profile()` prints row counts, blanks per column, and
duplicate rows:

```python
from shopflow.extract import extract_all, profile
raw = extract_all()
for name, df in raw.items():
    profile(df, name)
```

## Python patterns used here

| Pattern | Where |
|---|---|
| Dict comprehension `{k: f(k) for k in ...}` | `extract_all` |
| Type hints `-> dict[str, pd.DataFrame]` | every function |
| `pathlib.Path` and the `/` operator | `raw_dir / f"{name}.csv"` |
| Default arguments pulled from config | `raw_dir=config.RAW_DIR` |

## Exercises

1. Extend `profile()` to also print the number of **unique values** per column
   (`df.nunique()`). Which column in `orders` has the fewest?
2. Add `extract_all` support for a new file: create `data/raw/regions.csv` by hand and make
   `extract_all` pick it up. (Make the file list a constant at the top of the module.)
3. **Stretch:** write `profile` so it also prints the **min and max string length** for each
   column. Why might that help you spot bad dates?

## Checkpoint

Run profile and answer: how many blank emails? How many duplicate order rows? Compare with
Guide 03's results later; they should match.
