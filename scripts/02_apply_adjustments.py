"""Apply DSC revision + loss-sharing gross-up to loan_master and rebuild loss_attrib.

Per institution policy (`adjustment_functions.txt`):
  - `revised_dsc`   replaces `Underwritten DSCR` for IO loans in periods 2/3.
  - `adjusted_loss` grosses up `Lifetime Net Credit Loss Amount` from Fannie Mae's
                    net-of-loss-sharing reporting to the lender's full exposure.

Both adjustments are appended as new columns; the original FNMA fields are
retained for traceability.

This script also REBUILDS loss_attrib using `adjusted_loss`, replacing the
behavior of the prior 02_build_loss_attrib.py.

Usage:
    python scripts/02_apply_adjustments.py
    python scripts/02_apply_adjustments.py --sample
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib_msa as L  # noqa: E402


def apply(master_path: Path, loss_path: Path) -> None:
    print(f"[adjust] reading {master_path.name}")
    df = pd.read_parquet(master_path)
    n = len(df)
    print(f"[adjust] {n:,} loans loaded")

    # ---- DSC revision ----
    # 1. Tag each loan with its DSC reporting period from Note Date.
    df[L.COL_DSC_PERIOD] = df[L.COL_NOTE_DATE].apply(L.dsc_period)
    # 2. Monthly interest-only payment.
    df["_emi_int"] = (df[L.COL_ORIG_UPB] * df[L.COL_ORIG_RATE]) / 1200.0
    # 3. Monthly P&I payment (uses 360-month proxy for IO/Balloon loans).
    df["_emi_pi"] = df.apply(
        lambda r: L.dsc_pi(r[L.COL_ORIG_RATE], r[L.COL_AMORT_TYPE],
                            r[L.COL_AMORT_TERM], r[L.COL_ORIG_UPB]),
        axis=1,
    )
    # 4. Recomputed DSCR if we replaced IO payments with P&I payments.
    df["_adj_dsc"] = (df["_emi_int"] / df["_emi_pi"]) * df[L.COL_UW_DSCR]
    # 5. Policy: use recomputed value only for certain period × IO × product combos.
    df[L.COL_REVISED_DSCR] = df.apply(
        lambda r: L.revised_dsc_value(r[L.COL_DSC_PERIOD], r[L.COL_AMORT_TYPE],
                                        r[L.COL_LOAN_PRODUCT], r["_adj_dsc"],
                                        r[L.COL_UW_DSCR]),
        axis=1,
    )
    # Drop intermediates — keep the parquet lean.
    df = df.drop(columns=["_emi_int", "_emi_pi", "_adj_dsc"])

    # ---- Loss gross-up ----
    df[L.COL_ADJUSTED_LOSS] = df.apply(
        lambda r: L.adjust_loss(r[L.COL_NET_LOSS], r.get(L.COL_LOSS_SHARING)),
        axis=1,
    )

    # ---- Quick sanity printout ----
    print()
    print("[adjust] DSC revision coverage:")
    coverage = (
        df.assign(adjusted=lambda d: d[L.COL_REVISED_DSCR] != d[L.COL_UW_DSCR])
          .groupby([L.COL_DSC_PERIOD, L.COL_AMORT_TYPE, "adjusted"], dropna=False)
          .size()
          .reset_index(name="n")
    )
    for _, row in coverage.iterrows():
        print(f"  period={row[L.COL_DSC_PERIOD]!s:<5} "
              f"am_type={str(row[L.COL_AMORT_TYPE])[:35]:<35} "
              f"adjusted={row['adjusted']!s:<5} {row['n']:>6,}")
    print()
    print("[adjust] Loss adjustment by loss-sharing type (loans with loss > 0):")
    loss_loans = df[df[L.COL_NET_LOSS] > 0]
    summary = (
        loss_loans.groupby(L.COL_LOSS_SHARING, dropna=False)
                  .agg(n=(L.COL_NET_LOSS, "size"),
                       gross_loss_net=(L.COL_NET_LOSS, "sum"),
                       gross_loss_adj=(L.COL_ADJUSTED_LOSS, "sum"))
                  .reset_index()
    )
    for _, r in summary.iterrows():
        ratio = r['gross_loss_adj'] / r['gross_loss_net'] if r['gross_loss_net'] else float('nan')
        print(f"  loss_sharing={str(r[L.COL_LOSS_SHARING])[:25]:<25} "
              f"n={r['n']:>4}  net_loss=${r['gross_loss_net']:>15,.0f}  "
              f"adj_loss=${r['gross_loss_adj']:>15,.0f}  ratio={ratio:.3f}")

    # ---- Write back ----
    df.to_parquet(master_path, index=False, compression="zstd")
    print(f"\n[adjust] wrote {master_path}  ({master_path.stat().st_size/1e6:.1f} MB, {df.shape[1]} cols)")

    # ---- Rebuild loss_attrib using adjusted_loss ----
    loss = df[df[L.COL_ADJUSTED_LOSS] > 0].copy()
    loss["Event_Date"] = loss[L.COL_CREDIT_EVENT_DATE]
    loss["Event_Date"] = loss["Event_Date"].fillna(loss[L.COL_LIQ_DATE])
    loss["Event_Date"] = loss["Event_Date"].fillna(loss["Foreclosure Date"])
    loss["Loss_Year"] = pd.to_datetime(loss["Event_Date"], errors="coerce").dt.year

    out = loss[[
        L.COL_LOAN_NO, "MSA_Bucket", "Origination_Year",
        "Event_Date", "Loss_Year",
        L.COL_NET_LOSS, L.COL_ADJUSTED_LOSS, L.COL_LOSS_SHARING,
        L.COL_ORIG_UPB, L.COL_LIQ_CODE, L.COL_CREDIT_EVENT_TYPE,
    ]].copy()
    out.to_parquet(loss_path, index=False, compression="zstd")
    print(f"[adjust] wrote {loss_path}  ({out.shape[0]:,} loss rows)")

    by_year = (out.groupby("Loss_Year")[[L.COL_NET_LOSS, L.COL_ADJUSTED_LOSS]]
                  .sum().reset_index())
    print("\n[adjust] Adjusted vs net loss by year:")
    for _, r in by_year.iterrows():
        print(f"  {int(r['Loss_Year']):<5} "
              f"net=${r[L.COL_NET_LOSS]:>14,.0f}  "
              f"adj=${r[L.COL_ADJUSTED_LOSS]:>14,.0f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true")
    args = ap.parse_args()
    suffix = f"_{L.RELEASE_SUFFIX}" + ("_sample" if args.sample else "")
    master = L.DATA_DIR / f"loan_master{suffix}.parquet"
    loss = L.DATA_DIR / f"loss_attrib{suffix}.parquet"
    if not master.exists():
        raise SystemExit(f"missing {master} — run 00_build_loan_master.py first")
    apply(master, loss)


if __name__ == "__main__":
    main()
