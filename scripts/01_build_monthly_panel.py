"""Build monthly_panel_202512.parquet — slim monthly panel for the 4 MSAs + Overall.

Keeps only the columns needed for the delinquency (View 2) and loss-rate
(View 3) denominators. Drops 'Multiple'-city loans from market buckets but
keeps them in Overall.

Usage:
    python scripts/01_build_monthly_panel.py
    python scripts/01_build_monthly_panel.py --sample
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib_msa as L  # noqa: E402

PANEL_COLS = [
    L.COL_LOAN_NO,
    L.COL_REPORT_DATE,
    L.COL_PAY_STATUS,
    L.COL_SDQ,
    L.COL_UPB_CURRENT,
    L.COL_DQ_UPB,
    L.COL_MSA,
]


def build(src: Path, dst: Path) -> None:
    t0 = time.time()
    print(f"[monthly_panel] scan {src.name}")
    lf = pl.scan_csv(src, infer_schema_length=0, truncate_ragged_lines=False)

    schema_cols = lf.collect_schema().names()
    rename_map = {c: c.strip() for c in schema_cols if c != c.strip()}
    if rename_map:
        lf = lf.rename(rename_map)

    present = [c for c in PANEL_COLS if c in lf.collect_schema().names()]
    lf = lf.select(present)

    lf = lf.with_columns([
        L.parse_date_expr(L.COL_REPORT_DATE),
        L.parse_currency_expr(L.COL_UPB_CURRENT),
        L.parse_currency_expr(L.COL_DQ_UPB),
        L.msa_bucket_expr(L.COL_MSA),
    ])

    print("[monthly_panel] collecting...")
    df = lf.collect(engine="streaming")
    print(f"[monthly_panel] rows: {df.height:,}")
    counts = df.group_by("MSA_Bucket").len().sort("MSA_Bucket").to_dicts()
    print("[monthly_panel] MSA bucket row counts:")
    for r in counts:
        print(f"  {r['MSA_Bucket']:<16} {r['len']:>12,}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(dst, compression="zstd")
    print(f"[monthly_panel] wrote {dst}  ({dst.stat().st_size/1e6:.1f} MB)")
    print(f"[monthly_panel] elapsed: {time.time()-t0:.1f}s")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true")
    args = ap.parse_args()
    src = L.MAIN_SAMPLE if args.sample else L.MAIN_CSV
    suffix = f"_{L.RELEASE_SUFFIX}" + ("_sample" if args.sample else "")
    dst = L.DATA_DIR / f"monthly_panel{suffix}.parquet"
    build(src, dst)


if __name__ == "__main__":
    main()
