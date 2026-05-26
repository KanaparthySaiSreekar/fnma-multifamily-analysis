"""Build loan_master_202512.parquet — one row per loan.

Collapses the 2.5 GB monthly panel into ~1 row per Loan Number containing
acquisition-time fields (stable across the panel) and outcome fields (taken
from the most recent reporting row). Run once, then all five analysis views
read from the resulting parquet.

Usage:
    python scripts/00_build_loan_master.py                  # full main file
    python scripts/00_build_loan_master.py --sample         # main_file_sample.txt for smoke-testing
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib_msa as L  # noqa: E402

# Acquisition fields: stable per loan — first() is fine. Outcome fields:
# evolve over the panel — take the most-recent non-null after sorting by
# Reporting Period Date.
ACQ_COLS = [
    L.COL_ACQ_DATE,
    L.COL_NOTE_DATE,
    L.COL_ACQ_UPB,
    L.COL_ORIG_UPB,
    L.COL_UW_DSCR,
    L.COL_ACQ_LTV,
    L.COL_MSA,
    "Property City",
    "Property State",
    L.COL_PROP_TYPE,
    "Year Built",
    "Original Term",
    L.COL_ORIG_RATE,
    L.COL_AMORT_TYPE,
    L.COL_AMORT_TERM,
    "Interest Type",
    L.COL_LOAN_PRODUCT,
    L.COL_LOSS_SHARING,
    "Number of Properties at Acquisition",
    "Property Acquisition Total Unit Count",
]
OUTCOME_COLS = [
    L.COL_LIQ_CODE,
    L.COL_LIQ_DATE,
    "Foreclosure Date",
    L.COL_CREDIT_EVENT_DATE,
    L.COL_CREDIT_EVENT_TYPE,
    L.COL_NET_LOSS,
    L.COL_EVER_60,
    L.COL_UPB_CURRENT,
    "Maturity Date - Current",
    "Modification Indicator",
]

DATE_COLS = {
    L.COL_ACQ_DATE,
    L.COL_NOTE_DATE,
    L.COL_LIQ_DATE,
    "Foreclosure Date",
    L.COL_CREDIT_EVENT_DATE,
    L.COL_REPORT_DATE,
    "Maturity Date - Current",
}
NUMERIC_COLS = {
    L.COL_ACQ_UPB, L.COL_ORIG_UPB, L.COL_UW_DSCR, L.COL_ACQ_LTV, L.COL_NET_LOSS,
    L.COL_UPB_CURRENT, "Original Term", L.COL_ORIG_RATE, L.COL_AMORT_TERM,
    "Number of Properties at Acquisition", "Property Acquisition Total Unit Count",
}


def build(src: Path, dst: Path) -> None:
    t0 = time.time()
    needed = [L.COL_LOAN_NO, L.COL_REPORT_DATE] + ACQ_COLS + OUTCOME_COLS

    # Read everything as Utf8 first — wide CSV with quoted commas in MSA and
    # mixed blanks is safest read as strings, then cast explicitly.
    print(f"[loan_master] scan {src.name}")
    lf = pl.scan_csv(
        src,
        infer_schema_length=0,   # all Utf8
        ignore_errors=False,
        try_parse_dates=False,
        truncate_ragged_lines=False,
    )

    # Some samples have a stray leading space on ' Affordable Housing Type'.
    # Trim whitespace from all header names by renaming.
    schema_cols = lf.collect_schema().names()
    rename_map = {c: c.strip() for c in schema_cols if c != c.strip()}
    if rename_map:
        lf = lf.rename(rename_map)
        schema_cols = lf.collect_schema().names()

    present = [c for c in needed if c in schema_cols]
    missing = [c for c in needed if c not in schema_cols]
    if missing:
        print(f"[loan_master] WARN: missing columns ignored: {missing}")
    lf = lf.select(present)

    # Cast date and numeric columns.
    for c in present:
        if c in DATE_COLS:
            lf = lf.with_columns(L.parse_date_expr(c))
        elif c in L.CURRENCY_COLS:
            lf = lf.with_columns(L.parse_currency_expr(c))
        elif c in NUMERIC_COLS:
            lf = lf.with_columns(pl.col(c).cast(pl.Float64, strict=False))

    # Sort once so .last() picks the most-recent reporting row per loan.
    lf = lf.sort([L.COL_LOAN_NO, L.COL_REPORT_DATE])

    aggs = []
    for c in ACQ_COLS:
        if c in present:
            aggs.append(pl.col(c).drop_nulls().first().alias(c))
    for c in OUTCOME_COLS:
        if c in present:
            aggs.append(pl.col(c).drop_nulls().last().alias(c))
    aggs.append(pl.col(L.COL_REPORT_DATE).max().alias("Last Reporting Period"))

    grouped = lf.group_by(L.COL_LOAN_NO).agg(aggs)

    # Add derived columns.
    grouped = grouped.with_columns([
        L.msa_bucket_expr(L.COL_MSA),
        pl.col(L.COL_NOTE_DATE).dt.year().alias("Origination_Year"),
        L.is_distressed_expr(),
    ])

    print("[loan_master] collecting (this is the heavy step)...")
    df = grouped.collect(engine="streaming")
    print(f"[loan_master] rows: {df.height:,}  cols: {df.width}")
    counts = df.group_by("MSA_Bucket").len().sort("MSA_Bucket").to_dicts()
    print("[loan_master] MSA bucket counts:")
    for r in counts:
        print(f"  {r['MSA_Bucket']:<16} {r['len']:>10,}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(dst, compression="zstd")
    print(f"[loan_master] wrote {dst}  ({dst.stat().st_size/1e6:.1f} MB)")
    print(f"[loan_master] elapsed: {time.time()-t0:.1f}s")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true", help="use main_file_sample.txt")
    args = ap.parse_args()

    src = L.MAIN_SAMPLE if args.sample else L.MAIN_CSV
    suffix = f"_{L.RELEASE_SUFFIX}" + ("_sample" if args.sample else "")
    dst = L.DATA_DIR / f"loan_master{suffix}.parquet"
    build(src, dst)


if __name__ == "__main__":
    main()
