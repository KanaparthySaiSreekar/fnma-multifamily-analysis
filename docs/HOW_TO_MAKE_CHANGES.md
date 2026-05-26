# How to Make Changes — Methodology, Charts, Tables, Views

The iteration loop is fast: most changes are a notebook edit + a single command.
Use this matrix to figure out **which file to edit** and **what you need to re-run**.

---

## Change-type matrix

| What you want to change                                            | File(s) to edit                                | Rebuild parquets? | Re-run adjustments? | Re-execute notebook? | Refresh dashboard? |
|--------------------------------------------------------------------|------------------------------------------------|:-----------------:|:-------------------:|:--------------------:|:------------------:|
| Chart colors, fonts, axis labels, annotations                       | notebook cell (matplotlib code)                |         No        |         No          |         Yes          |   Optional¹        |
| Table columns / formatting                                          | notebook cell (`display(...)` and `save_view_json`) | No           |         No          |         Yes          |       Yes²         |
| Commentary text (the "So what?" markdown)                           | notebook markdown cell                         |         No        |         No          |   Yes (to embed)     |         No         |
| Threshold values (e.g., DSCR 1.2 → 1.25)                            | `scripts/lib_msa.py` *or* notebook cell        |         No        |         No          |         Yes          |       Yes²         |
| Time windows (pre-pandemic years, GFC range, DQ window)             | `scripts/lib_msa.py`                           |         No        |         No          |         Yes          |       Yes²         |
| Distress definition (add/remove liquidation codes)                  | `scripts/lib_msa.py` (`DISTRESS_LIQ_CODES`)    |        Yes        |         Yes         |         Yes          |       Yes²         |
| DSC adjustment scope (e.g., extend period 3 to IO/Amort/Balloon)   | `scripts/lib_msa.py` (`_PERIOD_3_IO_TYPES`)    |         No        |         Yes         |         Yes          |       Yes²         |
| Loss-sharing divisors (e.g., new Pari Passu share)                  | `scripts/lib_msa.py` (`_LOSS_SHARING_DIVISORS`)|         No        |         Yes         |         Yes          |       Yes²         |
| MSA list (add a 5th city, swap one out)                             | `scripts/lib_msa.py` (`MSA_PATTERNS`, `MSA_ORDER`) |    Yes        |         Yes         |         Yes          |       Yes²         |
| Add a new column from the raw CSV (e.g., LTV, Loan Product Type)    | `scripts/00_build_loan_master.py` + notebook  |        Yes        |         Yes         |         Yes          |       Yes²         |
| Add a brand-new view                                                | new notebook cells + new tab in `views.js`     |        No         |         No          |         Yes          |     Yes (hard)     |
| Dashboard layout, tab order, color scheme                           | `out/dashboard/index.html` or `views.js`       |        No         |         No          |         No           |   Yes (Ctrl-F5)    |
| New release of source data (e.g., 202603)                           | `scripts/lib_msa.py` (`RELEASE_SUFFIX`) + rerun pipeline | Yes      |         Yes         |         Yes          |       Yes²         |

¹ The notebook embeds PNGs; dashboard reads JSON. If you only changed visual styling on the matplotlib chart, the dashboard's Recharts version is unaffected. Refresh it only if you also updated `views.js`.

² Just refresh the browser tab — the dashboard re-fetches JSON on tab click.

---

## The four re-run commands (always run from project root, with venv activated)

```powershell
# 0. activate venv once per shell session
.\.venv\Scripts\Activate.ps1
$env:PYTHONIOENCODING="utf-8"   # avoids cp1252 print errors on Windows

# Rebuild parquets (only when the matrix above says "Yes" in the parquet column)
python scripts/00_build_loan_master.py        # ~6s — reads raw CSV, writes loan_master
python scripts/01_build_monthly_panel.py      # ~3s — slim monthly panel
python scripts/02_apply_adjustments.py        # ~3s — adds revised_dsc + adjusted_loss, rebuilds loss_attrib

# Re-execute notebook (writes PNGs + view{1..5}.json + scorecard.json)
python -m jupyter nbconvert --to notebook --execute --inplace analysis_fnma.ipynb

# Serve dashboard (leave running in its own terminal)
python -m http.server 8765
# then open http://localhost:8765/out/dashboard/
```

**Order matters**: `02_apply_adjustments.py` must run **after** `00_build_loan_master.py` and reads from its output. `01_build_monthly_panel.py` is independent and can run any time.

**Wall-clock cost reference:**
- All 3 builders: ~12 seconds total
- Full notebook execution: ~25 seconds
- So a methodology change → updated dashboard takes ~1 minute end-to-end.

---

## Cell-ID cheat sheet (for `NotebookEdit` or jupyter)

The notebook cells have stable IDs so you can target them precisely:

| Cell ID    | Type     | Content                                |
|------------|----------|----------------------------------------|
| `cell-00`  | markdown | Title + story-arc intro                |
| `cell-01`  | markdown | Setup instructions                     |
| `cell-02`  | code     | Imports, paths, palette, data load     |
| `cell-03`  | markdown | View 1 header + question               |
| `cell-04`  | code     | **View 1 — Loan Growth**               |
| `cell-05`  | markdown | View 1 commentary                      |
| `cell-06`  | markdown | View 2 header                          |
| `cell-07`  | code     | **View 2 — Delinquency**               |
| `cell-08`  | markdown | View 2 commentary                      |
| `cell-09`  | markdown | View 3 header                          |
| `cell-10`  | code     | **View 3 — GFC Loss Rate**             |
| `cell-11`  | markdown | View 3 commentary                      |
| `cell-12`  | markdown | View 4 header                          |
| `cell-13`  | code     | **View 4 — DSCR < 1.2**                |
| `cell-14`  | markdown | View 4 commentary                      |
| `cell-15`  | markdown | View 5 header                          |
| `cell-16`  | code     | **View 5 — Distress %**                |
| `cell-17`  | markdown | View 5 commentary                      |
| `cell-18`  | markdown | Scorecard header                       |
| `cell-19`  | code     | **5×5 Scorecard heatmap**              |
| `cell-20`  | markdown | Final read-out for senior management   |
| `cell-21`  | markdown | Data caveats                           |

---

## Worked examples

### Example 1 — Change the DSCR threshold from 1.2 to 1.25

**Edit** `analysis_fnma.ipynb` cell `cell-13`, line:
```python
v4['thin'] = v4[L.COL_UW_DSCR] < 1.2
# becomes:
v4['thin'] = v4[L.COL_UW_DSCR] < 1.25
```
Also update the chart title and commentary text (`cell-12`, `cell-14`).

**Re-run:** notebook only.
```powershell
python -m jupyter nbconvert --to notebook --execute --inplace analysis_fnma.ipynb
```

**Refresh:** http://localhost:8765/out/dashboard/ → View 4 tab.

---

### Example 2 — Include "Other Liquidation" in the distress definition

**Edit** `scripts/lib_msa.py`:
```python
DISTRESS_LIQ_CODES = {"Foreclosure", "Deed-in-Lieu", "Discounted Payoff",
                      "Third Party Sale", "Other Liquidation"}  # added
```

**Re-run:** rebuild loan_master (the `is_distressed` flag is computed there), then notebook.
```powershell
python scripts/00_build_loan_master.py
python scripts/02_build_loss_attrib.py     # also depends on loan_master
python -m jupyter nbconvert --to notebook --execute --inplace analysis_fnma.ipynb
```

Don't forget to update the View 5 commentary text — it currently states that Other Liquidation is excluded.

---

### Example 3 — Add a 5th market (e.g., Phoenix)

**Edit** `scripts/lib_msa.py`:
```python
MSA_ORDER = ["Overall", "Atlanta", "Miami", "Indianapolis", "Salt Lake City", "Phoenix"]
FOCUS_MSAS = ["Atlanta", "Miami", "Indianapolis", "Salt Lake City", "Phoenix"]

MSA_PATTERNS = {
    "Indianapolis": "INDIANAPOLIS",
    "Atlanta": "ATLANTA",
    "Miami": "MIAMI",
    "Salt Lake City": "SALT LAKE CITY",
    "Phoenix": "PHOENIX",
}

PALETTE = {
    "Overall": "#4b5563",
    "Atlanta": "#2563eb",
    "Miami": "#dc2626",
    "Indianapolis": "#059669",
    "Salt Lake City": "#d97706",
    "Phoenix": "#9333ea",   # added (purple)
}
```

Then update `msa_bucket_expr` in the same file to add a `.when(s.str.contains("PHOENIX"))` branch.

Mirror the addition to the dashboard palette in `out/dashboard/views.js` (the `PALETTE` constant) and the `MSAS` array.

**Re-run:** full pipeline (parquets rebuild because the bucket label is baked in).

---

### Example 4 — Tweak a chart color or annotation only

**Edit** the relevant cell directly; no other file changes needed.
**Re-run:** notebook. Refresh dashboard only if you also touched `views.js`.

---

### Example 5 — Add a new view (e.g., LTV distribution by vintage)

1. Add `Loan Acquisition LTV` to `OUTCOME_COLS` or `ACQ_COLS` in `scripts/00_build_loan_master.py` (it's already there).
2. Add two new cells in the notebook after `cell-17` (View 5 commentary):
   - Markdown header
   - Code cell that computes, plots, and `save_view_json('view6', ...)`.
3. In `out/dashboard/views.js`:
   - Add a `View6` component (copy `View4`'s structure as a template).
   - Add it to the `TABS` array.

**Re-run:** rebuild loan_master, then notebook, then refresh dashboard.

---

## Where the methodology lives (single source of truth per concern)

| Concern                     | Single source of truth                                       |
|-----------------------------|--------------------------------------------------------------|
| MSA bucketing               | `scripts/lib_msa.py` → `MSA_PATTERNS`, `msa_bucket_expr()`   |
| Distress definition         | `scripts/lib_msa.py` → `DISTRESS_LIQ_CODES`, `is_distressed_expr()` |
| Currency string parsing     | `scripts/lib_msa.py` → `parse_currency_expr()`, `CURRENCY_COLS` |
| Date string parsing         | `scripts/lib_msa.py` → `parse_date_expr()` (handles both formats) |
| Time windows                | `scripts/lib_msa.py` → `PRE_PANDEMIC_*`, `LAST_2YR_*`, `LAST_10YR_*`, `GFC_*`, `DQ_WINDOW_*` |
| Release version             | `scripts/lib_msa.py` → `RELEASE_SUFFIX = "202512"`           |
| Color palette               | `scripts/lib_msa.py` → `PALETTE` (must mirror in `views.js`) |
| Chart styling per view      | The view's code cell in the notebook                         |
| Dashboard layout / tabs     | `out/dashboard/views.js`                                     |
| Dashboard CSS               | `out/dashboard/index.html` (inline `<style>`)                |

**Rule of thumb:** if a value or definition is used in more than one view, it
belongs in `lib_msa.py`. View-specific knobs stay in the notebook cell.
