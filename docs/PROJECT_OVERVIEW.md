# Project Overview — FNMA Multifamily Underwriting & Performance Analysis

## What this project is

A senior-management-ready analysis of Fannie Mae's Multifamily Loan Performance Data
(MFLPD, December 2025 release), benchmarked **overall** and across **4 focus
markets**: Atlanta, Miami, Indianapolis, Salt Lake City.

It answers one strategic question — *"Where should the institution lean into
multifamily lending, and where should it pull back?"* — through 5 views
that together form a top-to-bottom credit story.

---

## Why each piece exists

### The 5 views (and the question each one answers)

| # | View                                              | Question                                                | Key field(s) used                                              |
|---|---------------------------------------------------|---------------------------------------------------------|----------------------------------------------------------------|
| 1 | Loan Growth — Origination UPB CAGR                | Where is volume? (opportunity sizing)                   | `Loan Acquisition UPB`, `Note Date`                            |
| 2 | Peak Delinquency (60+ / 90+ DQ, last 24 months)   | Who is stressed right now? (surveillance)               | `Loan Payment Status`, `UPB - Current`, `Reporting Period Date`|
| 3 | Peak GFC Loss Rate (2008–2013)                    | Who breaks worst in a recession? (tail-risk capital)    | `Lifetime Net Credit Loss Amount`, `Credit Event Date`         |
| 4 | % loans with Underwritten DSCR < 1.2 (10 vintages)| Are recent loans underwritten thinly? (credit drift)    | `Underwritten DSCR`, `Original UPB`, `Note Date`               |
| 5 | Distressed Loans % (10 vintages)                  | Which vintages actually broke? (realized outcomes)      | `Liquidation/Prepayment Code`, `Credit Event Type`             |

Views 4 and 5 are deliberately paired: View 4 is the leading indicator (underwriting
softness now), View 5 is the lagging confirmation (actual distress later).
The scorecard sits on top and is a 5×5 heatmap (5 scopes × 5 metrics).

---

## Decisions locked early (and why)

| Decision                  | Choice                                                       | Reason                                                  |
|---------------------------|--------------------------------------------------------------|---------------------------------------------------------|
| Pre-pandemic CAGR window  | **2017 → 2019** (2-yr CAGR)                                  | Standard MBA/Fed baseline; avoids 2020 distortion       |
| Last-2-yr CAGR window     | **2024 → 2025**                                              | Most recent complete years (2026 is partial)            |
| Distress definition       | `Liq Code ∈ {Foreclosure, DIL, DPO, 3rd-Party Sale}` OR `Credit Event = REO` | Excludes Other Liquidation (FAQ Q32 — ARM-to-fixed conversions, not real distress) |
| MSA match                 | Substring on `Metropolitan Statistical Area`                 | Captures the full metro footprint, not just core city   |
| DSCR thin threshold       | `revised_dsc < 1.2`                                          | Standard "thin coverage" threshold (<20% cushion). Uses revised DSCR per institution policy |
| Loss metric               | `adjusted_loss` (gross of FNMA loss-sharing)                 | Reflects the lender's actual exposure, not FNMA's net   |

These are all centralized as constants in `scripts/lib_msa.py`.

---

## Institution-policy adjustments (from `adjustment_functions.txt`)

Two methodology adjustments are applied to every DSCR and loss number in the
analysis. They are implemented in `scripts/lib_msa.py` and materialized into
the loan_master parquet by `scripts/02_apply_adjustments.py`. **Original FNMA
fields are retained alongside the adjusted values for traceability.**

### DSC revision (`revised_dsc`)

`Underwritten DSCR` understates coverage stress for Interest-Only loans because
its denominator uses IO (interest-only) payments rather than a full P&I payment.
The revised DSCR recomputes the ratio using a P&I-equivalent payment
(`numpy_financial.pmt`), then **keeps the recomputed value only** for these
loan segments:

| DSC period (by Note Date)         | Amortization types adjusted                              | Loan products    |
|-----------------------------------|----------------------------------------------------------|------------------|
| 1: ≤ 2012-02-29                   | none — UW DSCR used as-is                                | n/a              |
| 2: 2012-03-01 → 2017-11-30        | Interest Only/Balloon, Interest Only/Amortizing/Balloon  | DUS or Non-DUS   |
| 3: > 2017-11-30                   | Interest Only/Balloon **only**                           | any              |

For IO loans, the revised DSCR is always **lower** than the UW DSCR, so the "thin coverage" share is materially higher under the adjusted methodology.

**Material impact**: the 10-yr overall average of "thin DSCR" UPB share jumps from **1.3% (UW DSCR)** to **9.9% (revised DSCR)**. For 2025 originations, Salt Lake City goes from 0% thin to **62% thin** — revealing that the SLC growth story is dominated by IO products.

### Loss gross-up (`adjusted_loss`)

`Lifetime Net Credit Loss Amount` is reported by Fannie Mae **net of their
loss-sharing share with the lender**. The institution's lending decisions are
based on the lender's *full* exposure, so net losses are grossed up by the
inverse of FNMA's share:

| Loss Sharing Type        | Divisor | Gross-up factor | Loans w/ loss>0 (FNMA data) |
|--------------------------|--------:|----------------:|----------------------------:|
| Pari Passu               |   0.66  |     1.515×      |          175                |
| Standard DUS             |   0.826 |     1.211×      |          419                |
| (blank — mostly pre-2008)|   0.69  |     1.449×      |           14                |
| No Lender Loss Sharing   |   1.00  |     1.000×      |           28                |
| Full Lender Loss         |   1.00  |     1.000× *    |            1                |

\* not explicitly in the policy file — currently passes through. **Flag for confirmation.**

NaN losses → 0. Negative losses (recoveries) → 0.

**Material impact**: Atlanta's GFC peak loss rate goes from 261 bps (net) → **352 bps (adjusted)**. Total GFC-era losses 2008–2013 go from $802M net → **$1.03B adjusted**.

### Adjustment coverage flags (verify with policy owner)

These are policy choices in `adjustment_functions.txt` that have material
implications and should be confirmed:

1. **Period 3 adjusts only "Interest Only/Balloon" loans** — but 14,003 loans
   have "Interest Only/Amortizing/Balloon" in period 3 and are **not** adjusted.
   If the intent was to capture all IO loans in period 3, expand
   `_PERIOD_3_IO_TYPES` in `lib_msa.py`.
2. **"Full Lender Loss" loss-sharing type** exists for 21 loans (1 with realized
   loss of $3M) but is **not listed in the FNMA glossary** (which only documents
   No Lender Loss Sharing / Pari Passu / Standard DUS). The adjustment function
   has no explicit branch for it and currently passes through as-is. Probably
   correct (label suggests lender bore 100% → net = gross), but worth confirming.
3. **Date used for DSC period** is `Note Date` — the origination date. The
   policy file does not specify which date; we chose Note Date because DSC is
   an origination-time concept. Alternative: Acquisition Date.

---

## Repo layout

```
fnma/
├── CLAUDE.md                          # project rules + data quirks (source of truth)
├── adjustment_functions.txt           # institution policy: DSC revision + loss gross-up
├── analysis_fnma.ipynb                # the storytelling notebook — runs end-to-end
├── scripts/
│   ├── lib_msa.py                     # shared helpers: MSA bucketing, distress predicate,
│   │                                   #   currency/date parsers, adjustment functions, palette
│   ├── 00_build_loan_master.py        # one-row-per-loan parquet (acq snapshot + outcomes)
│   ├── 01_build_monthly_panel.py      # slim monthly panel (for DQ + loss-rate denominators)
│   └── 02_apply_adjustments.py        # adds revised_dsc + adjusted_loss; rebuilds loss_attrib
├── out/
│   ├── data/                          # parquet caches + per-view JSONs
│   │   ├── loan_master_202512.parquet
│   │   ├── monthly_panel_202512.parquet
│   │   ├── loss_attrib_202512.parquet
│   │   ├── view1.json … view5.json
│   │   └── scorecard.json
│   ├── charts/                        # PNG exports of every view
│   └── dashboard/
│       ├── index.html                 # React + Recharts via CDN
│       └── views.js                   # one Recharts component per view
└── docs/                              # ← you are here
```

All derived artifact filenames carry the release suffix `_202512` so a future
quarterly refresh is a clean rebuild and never silently overwrites a prior cycle.

---

## How a number flows through the system (end-to-end trace)

Tracing a single number — the Atlanta peak GFC loss rate of **261 bps** — through every layer:

1. **Raw CSV** (`FNMA_MF_Loan_Performance_Data_202512.csv`)
   - Each monthly row contains `Lifetime Net Credit Loss Amount` (string `$1,234.56`)
     and `Credit Event Date` (string `YYYY-MM-DD`) for foreclosed Atlanta loans.

2. **`scripts/00_build_loan_master.py`**
   - `polars.scan_csv` reads all rows as strings (safest for wide mixed-type CSV).
   - `parse_currency_expr` strips `$` and `,`, converts `(x)` → `-x`, casts to Float64.
   - `parse_date_expr` parses `YYYY-MM-DD` (with `M/D/YYYY` fallback for the sample file).
   - Group-by `Loan Number`, take `.last()` of outcome columns → one row per loan.
   - `msa_bucket_expr` maps the verbose MSA string to one of {Atlanta, Miami, Indianapolis, Salt Lake City, Other}.
   - Writes `out/data/loan_master_202512.parquet`.

3. **`scripts/02_build_loss_attrib.py`**
   - Reads the loan_master parquet, filters to `Lifetime Net Credit Loss Amount > 0`.
   - Derives `Loss_Year` from `coalesce(Credit Event Date, Liquidation Date, Foreclosure Date).year`.
   - Writes `out/data/loss_attrib_202512.parquet`.

4. **`scripts/01_build_monthly_panel.py`**
   - Same CSV scan, but keeps the full monthly grain for `Loan Payment Status`, `UPB - Current`, `Reporting Period Date`.
   - This is the denominator source for both View 2 (DQ rate) and View 3 (loss rate).

5. **Notebook View 3 (`cell-10`)**
   - Numerator: `sum(Lifetime Net Credit Loss Amount)` per `MSA_Bucket × Loss_Year` from `loss_attrib`.
   - Denominator: **monthly** total outstanding UPB per `MSA_Bucket × Year × Month` summed, then averaged across the 12 months in the year. This gives true *average outstanding balance*.
   - Rate = numerator ÷ denominator, expressed in bps.
   - For Atlanta in 2012: numerator ≈ $X, denominator ≈ $Y, rate = 261 bps.
   - Writes PNG to `out/charts/view3_gfc_loss_202512.png` and JSON to `out/data/view3.json`.

6. **Recharts dashboard (`out/dashboard/views.js`)**
   - `View3` component fetches `view3.json`, transforms it into Recharts-ready row arrays, and renders a line chart with the 261 bps point annotated.
   - Tab is rendered when the user clicks "3 · GFC Loss" in the dashboard.

The same flow applies to every other view — only the aggregation logic in the
notebook cell changes.

---

## Critical data quirks (per `CLAUDE.md` and the FAQ PDF)

These are the ones the analysis actively handles:

- **`Other Liquidation`** includes ARM-to-fixed conversions (FAQ Q32) — **excluded** from the distress definition.
- **`"Multiple"`-property loans** put the literal string `"Multiple"` in `Property City/State/MSA` — bucketed as `Other`, kept in `Overall` but excluded from market-level cuts.
- **Blanks ≠ zero** for older vintages — Underwritten DSCR (pre-2007), Loss-Sharing % (pre-2008), Modification fields (pre-2010). The analysis treats them as null and excludes from rate denominators.
- **Quarterly refresh rewrites history** — acquisition rows and `Lifetime Net Credit Loss Amount` can change between releases (FAQ Q18). All derived artifacts carry the `_202512` suffix.
- **Right-censoring** — 2023–2025 vintages have not had time to deteriorate; View 5 results for these years are a floor, called out explicitly in the commentary.

---

## Bugs found and fixed during the build (institutional knowledge)

| Bug | Symptom | Root cause | Fix |
|---|---|---|---|
| 1. Date format | All `Date` columns in loan_master parquet were null | Real CSV uses `YYYY-MM-DD`; CLAUDE.md and the sample file use `M/D/YYYY` | `parse_date_expr` now tries ISO then US format via `pl.coalesce` |
| 2. Currency strings | `Lifetime Net Credit Loss Amount` was all null after cast | Real CSV uses `$1,234.56` and `($x)` for negatives; cast to Float64 silently dropped them | Added `parse_currency_expr` in `lib_msa.py` |
| 3. `NaN` in JSON | Dashboard would fail to render — `JSON.parse` rejects `NaN` | Python `json.dumps` writes `NaN` by default | `_clean()` recursively replaces NaN/NaT with `None` before serialization |
| 4. Missing Overall in V2/V3 tables | Scorecard cells for Overall × {DQ, GFC} showed NaN | The peak tables iterated only over `FOCUS` (4 MSAs), not `MSA_ORDER` (5) | Loop now uses `MSA_ORDER` |
| 5. V1 secondary chart scale | MSA lines invisible — Overall ($40-80B) dwarfed them ($0-3B) | Single shared y-axis | Overall moved to a `twinx()` secondary axis |
| 6. Windows console encoding | Builders crashed on `print(polars_df)` | Polars uses Unicode box-drawing characters; Windows console default is cp1252 | Replaced `print(df)` with row-by-row ASCII formatting |

The methodology lessons here (especially #1 and #2) live in the code; the
*why* lives in this document.

---

## The story the data tells (for the readout)

**Numbers below reflect the institution-policy adjustments** (revised DSCR for
View 4, gross-of-loss-sharing losses for View 3).

| Market | Verdict | Evidence |
|---|---|---|
| **Atlanta** | 🔴 Pull back | -30.8% YoY origination, 2.15% peak 60+ DQ (still climbing), **352 bps** GFC peak (worst, adjusted), 2.24% of 2023 cohort distressed |
| **Miami** | 🟡 Tighten — but stronger conditions than initially thought | +31% growth, but **50.2% of 2025 originations had revised DSCR < 1.2** — extreme IO concentration |
| **Indianapolis** | 🟢 Continue (cleanest of the four) | +37.7% growth, 0% DQ, 93 bps GFC peak, 9.2% recent thin DSCR (lowest among the markets), 0% distress |
| **Salt Lake City** | 🟡 **DOWNGRADED** — verify before entering | +148.5% YoY (small base), **62% of 2025 originations had revised DSCR < 1.2** — the highest in the dataset. Growth story is largely IO product |

**Key insight after adjustments**: the original analysis flagged Miami as the
"thin DSCR" market (6.5% unadjusted). The revised DSCR reveals that **Salt
Lake City (47.9% recent average) and Miami (26.4%) both run materially hot on
IO product concentration**, while Indianapolis (9.2%) is the only genuinely
clean entry. This is a meaningful re-ordering of the recommendation set.

The leading→lagging linkage still holds: **Atlanta's realized distress in
the 2023 cohort is the kind of outcome that high revised-thin-DSCR shares
in Miami and SLC predict for their 2025 cohorts in 2027–28.**
