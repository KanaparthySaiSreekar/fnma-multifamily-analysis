# FNMA Multifamily Loan Performance Data

This folder holds Fannie Mae's Multifamily Loan Performance Data (MFLPD) distribution and supporting docs. No application code yet — work is **exploratory analysis in Python**. The glossary and FAQ PDFs are the source of truth for column meanings and data-quirk semantics; consult them before guessing.

## Files

| File | Role |
|---|---|
| `FNMA_MF_Loan_Performance_Data_202512.csv` | **Main file** — 2.5 GB, 62 cols, one row per loan per `Reporting Period Date` (monthly panel). |
| `FNMA_MF_LOAN_Current DSCR_122025.csv` | **DSCR file** — 3 cols (`Loan Number, Year, Year DSCR`). Joins to main on `Loan Number`. |
| `main_file_sample.txt`, `dscr_file_sample.txt` | Tiny samples with identical schemas — **prototype here first**. |
| `Multifamily.zip`, `Multifamily_DSCR.zip` | Zipped originals of the two CSVs. |
| `mflpd-glossary-file-layout.pdf` | Column positions, definitions, data types, allowable values. |
| `mflpd-faqs.pdf` | Dataset semantics, gotchas, update cadence (FAQ Q15–Q33 are the load-bearing ones). |

## Working with the data

- **Prototype against `*_sample.txt` first.** The 2.5 GB main file will OOM `pd.read_csv` and is slow even to `head`. Only point at the full file once the query shape is right.
- **Reading the main file**: use `polars.scan_csv` (lazy) or `pd.read_csv(..., chunksize=...)`. Never `pd.read_csv` the whole thing. Excel will silently truncate it (Fannie Mae FAQ Q19).
- **`Loan Number` is a string** (glossary: VARCHAR2). Read as `dtype=str` / `pl.Utf8` to preserve leading zeros when joining.
- **Main file is a monthly panel**, not one row per loan. Most analyses need `groupby('Loan Number')` first (e.g., `.last()` for latest status, `.first()` for acquisition snapshot).
- **Multi-property loans** put the literal string `"Multiple"` in Property City/State/Zip/MSA/Year Built and leave Unit Count / Occupancy blank. Filter or special-case.
- **Blanks ≠ zero.** Many fields are blank for older vintages: Amortization Term / Loss Sharing / Modified Loss Sharing % (pre-2008), Physical Occupancy (pre-2007), Delinquency UPB (pre-2005 when `SDQ=Y`), Modification fields (pre-2010), `Year DSCR` (pre-2007), Affordable Housing Type (pre-2014).
- **Dates** arrive as `M/D/YYYY` strings. On Windows use `pd.to_datetime(s, format='%m/%d/%Y')` or `pl.col(c).str.to_date('%-m/%-d/%Y', strict=False)`.
- **`Prepayment Provision`** is a sequential code like `"YM(114), See Issuance Documents(6)"` — parse the tokens; don't string-compare the whole field.
- **`Liquidation/Prepayment Code = "Other Liquidation"`** includes ARM-to-fixed conversions and forward-loan collapses (FAQ Q32) — these aren't real liquidations; filter or annotate before computing default/prepay rates.
- **Quarterly refresh changes history.** Acquisition rows and `Lifetime Net Credit Loss Amount` can change between releases (FAQ Q18). Embed the source filename's date suffix (`_202512`) in any cached/derived artifact name.

## Environment

- Shell is **PowerShell on Windows 11** — use PowerShell syntax in shell snippets (`$null`, `$env:VAR`, backtick line continuation), and quote paths with spaces.
- No venv yet. First-time setup: `python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install polars pandas pyarrow duckdb matplotlib jupyter`. Don't auto-install — surface the command and let the user run it.
- Not a git repo. If/when initialized, add `*.csv`, `*.zip`, `.venv/`, and `out/` to `.gitignore` — the raw data is large and redistribution is restricted (FAQ Q34).

## Workflow

- Prefer **polars** (or **DuckDB**) for anything touching the main file. Pandas is fine for the DSCR file and for post-aggregation frames.
- Drop ad-hoc scripts in `./scripts/` and notebooks at the root; write derived outputs to `./out/` (create on demand).
- Don't paste rows from the main file into chat — read with a tool.
