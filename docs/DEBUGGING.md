# Debugging Guide

When something breaks, start at the **layer closest to the symptom** and walk
back toward the data. Most bugs in this stack are at the read/parse boundary
(layer 1) or the JSON-serialization boundary (layer 4) — not in the analysis logic.

The 5 layers (numerator-first ordering):

```
┌─────────────────────────────────────────────────────┐
│ 5. Dashboard (Recharts) — visual issues             │
│ 4. JSON files in out/data/   — wrong/missing values │
│ 3. Notebook analysis cells   — wrong aggregation    │
│ 2. Parquet caches            — bad bucket/cast/date │
│ 1. Raw CSV + builders        — format mismatch      │
└─────────────────────────────────────────────────────┘
```

---

## Layer 1 — Raw CSV / Builders

### Symptom: A builder script throws an error or finishes with surprising row counts

**Quick checks:**

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONIOENCODING="utf-8"

# Confirm both CSVs exist and are readable
ls *.csv

# Run a builder on the sample first — should always succeed
python scripts/00_build_loan_master.py --sample
```

**Inspect the raw header & one column's raw values:**
```powershell
python -c @'
import polars as pl
lf = pl.scan_csv(r"FNMA_MF_Loan_Performance_Data_202512.csv", infer_schema_length=0)
cols = lf.collect_schema().names()
print("Total columns:", len(cols))
print("First 10:", cols[:10])

# Sample a problem column's raw text — replace "Underwritten DSCR" as needed
target = "Underwritten DSCR"
df = lf.select(target).filter((pl.col(target) != "") & (pl.col(target).is_not_null())).head(5).collect()
print(df)
'@
```

### Symptom: Numeric column comes back all-null in the parquet

You are hitting the **same bug we already fixed twice**:
- Currency columns are formatted `"$1,234.56"` / `"($x)"` — must use `L.parse_currency_expr`, not raw `cast(Float64)`.
- Date columns may be in `YYYY-MM-DD` or `M/D/YYYY` — `L.parse_date_expr` handles both.

If you added a new numeric column and it's all null:
1. Check what format the raw CSV uses (use the snippet above).
2. If currency: add the column name to `CURRENCY_COLS` in `scripts/lib_msa.py`.
3. If a different format (e.g., percent like `"45.5%"`): write a new parser expression next to `parse_currency_expr`.

### Symptom: `UnicodeEncodeError: 'charmap' codec can't encode...`

Windows console default encoding (cp1252) doesn't support Unicode box-drawing chars
in polars table prints. Always run with:
```powershell
$env:PYTHONIOENCODING="utf-8"
```
…before invoking Python in PowerShell.

### Symptom: A builder is *very* slow (> 30s on the full file)

Streaming should keep it under 10s for builders 00 and 01. If it's slow:
- Make sure you're using `.collect(engine="streaming")` not `.collect()` (default is non-streaming on some polars versions).
- Reduce the column list in `ACQ_COLS`/`OUTCOME_COLS`/`PANEL_COLS` — anything you don't actually use shouldn't be selected.
- Check disk: parquet writes to `out/data/`. If full, the write hangs without a clear error.

---

## Layer 2 — Parquet caches

### Inspect a parquet without running the notebook

```powershell
python -c @'
import polars as pl
df = pl.read_parquet(r"out/data/loan_master_202512.parquet")
print("rows:", df.height, "cols:", df.width)
print("dtypes:")
for c, t in df.schema.items():
    print(f"  {c:<40} {t}")
print()
print("MSA bucket counts:")
for r in df.group_by("MSA_Bucket").len().sort("MSA_Bucket").to_dicts():
    print(f"  {r['MSA_Bucket']:<16} {r['len']:>10,}")
'@
```

**Sanity checks to verify:**
- `loan_master` should have ~72k rows (one per loan).
- `Lifetime Net Credit Loss Amount` dtype should be `Float64` and `(col > 0).sum()` should be ~600+.
- `Note Date` dtype should be `Date`, not null for most rows.
- `is_distressed` column exists and `.sum()` is ~800.
- All 4 focus MSAs should appear in `MSA_Bucket` with ≥400 rows each.

### Symptom: focus MSA has zero rows

Check `MSA_PATTERNS` in `scripts/lib_msa.py` — the substring is case-sensitive against the **uppercased** MSA string. Add a `print(lm['Metropolitan Statistical Area'].sample(20).to_list())` cell in the notebook to see what the raw values look like.

### Symptom: `Origination_Year` is all null

`Note Date` failed to parse. Re-check date format (see Layer 1).

### Symptom: `revised_dsc` or `adjusted_loss` columns missing from loan_master

You ran `00_build_loan_master.py` but not `02_apply_adjustments.py`. The adjustments are a separate step. Run:
```powershell
.\.venv\Scripts\python.exe scripts\02_apply_adjustments.py
```

### Symptom: `revised_dsc` exists but equals `Underwritten DSCR` for many IO loans

Check the period:
- Period 1 loans (Note Date ≤ 2012-02-29) are never adjusted (per policy).
- Period 2 only adjusts DUS or Non-DUS loan products. Credit Facility or Bulk Delivery products fall through.
- Period 3 only adjusts `Interest Only/Balloon` (not `Interest Only/Amortizing/Balloon`).

This is documented as a flag-for-confirmation in `cell-21` of the notebook. To extend the period 3 adjustment scope, edit `_PERIOD_3_IO_TYPES` in `scripts/lib_msa.py`:
```python
_PERIOD_3_IO_TYPES = {"Interest Only/Balloon", "Interest Only/Amortizing/Balloon"}
```
Then re-run `02_apply_adjustments.py` and the notebook.

### Symptom: `adjusted_loss` looks too high (or too low) for a specific market

Print the per-loan adjustment to trace it:
```powershell
python -c @'
import pandas as pd
df = pd.read_parquet(r"out/data/loan_master_202512.parquet")
m = df[(df["MSA_Bucket"] == "Atlanta") & (df["Lifetime Net Credit Loss Amount"] > 0)]
print(m[["Loan Number", "Loss Sharing Type", "Lifetime Net Credit Loss Amount", "adjusted_loss"]].head(10))
'@
```

Reconcile against the divisor table in `scripts/lib_msa.py`:
- Pari Passu → divide net by 0.66 (gross-up factor 1.515)
- Standard DUS → divide net by 0.826 (gross-up factor 1.211)
- Blank → divide net by 0.69 (gross-up factor 1.449)
- No Lender Loss Sharing / Full Lender Loss → pass through

---

## Layer 3 — Notebook analysis cells

### Run a single cell interactively

```powershell
.\.venv\Scripts\python.exe -m jupyter notebook analysis_fnma.ipynb
```

In the browser: navigate to the failing cell, hit `Shift-Enter`. Read the traceback.

### Symptom: `KeyError` on a column name

Most likely the parquet doesn't contain that column. Check Layer 2 (`df.schema` printout above).

### Symptom: All values in a view are zero or NaN

Add a print before the aggregation:
```python
print("input rows:", len(df))
print("non-null in target col:", df[target_col].notna().sum())
print(df[target_col].describe())
```

### Symptom: A pandas `groupby(...).apply(...)` warning or error

Pandas 3 requires `include_groups=False` on `apply()` with a lambda. Already used everywhere in this codebase; if you add new groupby code, include that argument.

### Run all cells from the command line

Faster than the browser when you just want a refresh:
```powershell
$env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace analysis_fnma.ipynb
```

If a cell errors, nbconvert prints the traceback and stops. The notebook stays in the state of the last successful cell.

---

## Layer 4 — JSON files in `out/data/`

### Symptom: Dashboard shows "Failed to load: ..."

The JSON either doesn't exist or isn't valid. Run:

```powershell
ls out\data\*.json
python -m json.tool out\data\view1.json | Select-Object -First 20
```

If `json.tool` reports `Expecting value` or similar, the JSON is invalid. The most common cause is a `NaN` literal (Python's `json.dumps` emits `NaN` by default, which standard JSON parsers reject).

**Fix:** the notebook's `save_view_json` helper (in `cell-02`) routes everything through `_clean()` which converts NaN/NaT to `None`. If you've written a new view and skipped that helper, route through it.

### Symptom: A JSON value is `null` but you expected a number

That `null` came from a `NaN`/`NaT` in pandas, which `_clean()` deliberately converts. Check the source data — usually the upstream aggregation hit zero denominator or all-null inputs (e.g., Salt Lake City has zero GFC losses, so `peak_loss_rate` is `null`).

---

## Layer 5 — Dashboard

### Universal first step: open browser DevTools

`F12` or `Ctrl-Shift-I` → **Console** and **Network** tabs.

### Symptom: Page is blank except for the header

Almost always one of:

| Console message                                    | Cause                                  | Fix                                |
|----------------------------------------------------|----------------------------------------|------------------------------------|
| `Access to script ... has been blocked by CORS`    | Opened via `file:///`                  | Serve over HTTP (see DASHBOARD_SETUP.md) |
| `404 Not Found` on `views.js` or any JSON          | Server isn't running, or wrong path    | Start `python -m http.server 8765` from project root |
| `Unexpected token` in `views.js`                   | Babel syntax error in your edit        | Look at the line number; fix JSX  |
| `Recharts is not defined`                          | Recharts CDN didn't load               | Check Network tab; ensure unpkg.com is reachable |

### Symptom: Chart renders but with no data / empty axis

The JSON loaded but the shape doesn't match what the component expects. Compare:
1. The JSON shape (e.g., `python -m json.tool out\data\view2.json | head -30`)
2. The component code (e.g., `View2` in `views.js`) — what keys does it index into?

These two must match exactly. When you add a new field to the JSON in the notebook, mirror it in the component.

### Symptom: Tabs work but tab content doesn't update

Hard refresh: `Ctrl-Shift-R` (Chrome/Edge) or `Ctrl-F5`. The browser caches `views.js`.

### Symptom: Colors don't match the PNG version

The dashboard `PALETTE` in `out/dashboard/views.js` must mirror `PALETTE` in `scripts/lib_msa.py`. They are duplicated by design (JS can't import Python). When you add or rename a market, update both.

---

## "It worked yesterday, broken today" checklist

Most common causes of regressions in this codebase:

1. **New release of source CSV** — column positions or formats may have changed. Re-inspect via the Layer 1 snippet.
2. **Pulled latest polars/pandas** — verify nothing broke with `python -c "import polars, pandas; print(polars.__version__, pandas.__version__)"`. The current pinned-by-install versions tested: polars 1.41, pandas 3.0.
3. **`out/data/` was deleted** — rebuild via the full pipeline (see `HOW_TO_MAKE_CHANGES.md`).
4. **Edited a notebook cell and forgot to re-execute it** — symptoms: dashboard JSON has stale data, PNG looks fine. Fix: re-run the cell or the whole notebook via nbconvert.
5. **Edited `lib_msa.py` but didn't rebuild parquets** — symptoms: only some views reflect the change. Fix: rebuild parquets per the matrix in HOW_TO_MAKE_CHANGES.md.

---

## When stuck — what to capture for help

If you need to escalate or come back to a problem later, capture:

1. The exact command you ran and its full output (copy-paste, not screenshot).
2. The output of `git status` if this is in version control (it isn't yet — per CLAUDE.md).
3. The output of:
   ```powershell
   python -c "import polars, pandas, pyarrow; print('pl', polars.__version__, 'pd', pandas.__version__, 'pa', pyarrow.__version__)"
   ```
4. `ls out/data/` — confirms which artifacts exist and when they were generated.
5. For dashboard issues: a screenshot of the browser DevTools Console tab with errors visible.
