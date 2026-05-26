"""Shared helpers for the FNMA Multifamily analysis.

Centralizes MSA bucketing, the distress predicate, vintage windows, and the
color palette so scripts and the notebook stay consistent.
"""
from __future__ import annotations

import datetime as _dt
import math as _math
from pathlib import Path

import polars as pl

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "out" / "data"
CHART_DIR = PROJECT_ROOT / "out" / "charts"
DASHBOARD_DIR = PROJECT_ROOT / "out" / "dashboard"

MAIN_CSV = PROJECT_ROOT / "FNMA_MF_Loan_Performance_Data_202512.csv"
DSCR_CSV = PROJECT_ROOT / "FNMA_MF_LOAN_Current DSCR_122025.csv"
MAIN_SAMPLE = PROJECT_ROOT / "main_file_sample.txt"
DSCR_SAMPLE = PROJECT_ROOT / "dscr_file_sample.txt"

RELEASE_SUFFIX = "202512"

# 4 focus markets + Overall. Order matters: drives chart legend order.
MSA_ORDER = ["Overall", "Atlanta", "Miami", "Indianapolis", "Salt Lake City"]
FOCUS_MSAS = ["Atlanta", "Miami", "Indianapolis", "Salt Lake City"]

# Substring patterns (uppercase) matched against `Metropolitan Statistical Area`.
MSA_PATTERNS = {
    "Indianapolis": "INDIANAPOLIS",
    "Atlanta": "ATLANTA",
    "Miami": "MIAMI",
    "Salt Lake City": "SALT LAKE CITY",
}

# Distress definition locked with user: Liquidation/Prepayment Code in this set
# OR Credit Event Type = REO. Excludes Other Liquidation (FAQ Q32), Fully Paid*,
# Repurchase, Substitution, Dissolution.
DISTRESS_LIQ_CODES = {"Foreclosure", "Deed-in-Lieu", "Discounted Payoff", "Third Party Sale"}

# Vintage windows
PRE_PANDEMIC_START = 2017
PRE_PANDEMIC_END = 2019
LAST_2YR_START = 2024
LAST_2YR_END = 2025
LAST_10YR_START = 2016
LAST_10YR_END = 2025
GFC_START = 2008
GFC_END = 2013
DQ_WINDOW_START = "2024-05-01"
DQ_WINDOW_END = "2026-05-31"

# Consistent palette across PNGs and Recharts (matplotlib + hex for JS).
PALETTE = {
    "Overall": "#4b5563",          # slate
    "Atlanta": "#2563eb",          # blue
    "Miami": "#dc2626",            # red
    "Indianapolis": "#059669",     # green
    "Salt Lake City": "#d97706",   # amber
}


def msa_bucket_expr(col: str = "Metropolitan Statistical Area") -> pl.Expr:
    """Polars expression that buckets the MSA column into one of the 5 buckets.

    Uses uppercase substring matching. Loans with MSA == 'Multiple' or no match
    are bucketed as 'Other' (excluded from market-level cuts per CLAUDE.md).
    """
    s = pl.col(col).str.to_uppercase()
    expr = pl.when(s.str.contains("INDIANAPOLIS")).then(pl.lit("Indianapolis"))
    expr = expr.when(s.str.contains("ATLANTA")).then(pl.lit("Atlanta"))
    expr = expr.when(s.str.contains("MIAMI")).then(pl.lit("Miami"))
    expr = expr.when(s.str.contains("SALT LAKE CITY")).then(pl.lit("Salt Lake City"))
    return expr.otherwise(pl.lit("Other")).alias("MSA_Bucket")


def parse_date_expr(col: str) -> pl.Expr:
    """Parse a date string column to Date, trying ISO then US format.

    The full FNMA release uses YYYY-MM-DD; the supplied sample uses M/D/YYYY.
    CLAUDE.md documents the sample format; both are supported here.
    """
    s = pl.col(col)
    iso = s.str.strptime(pl.Date, format="%Y-%m-%d", strict=False)
    us = s.str.strptime(pl.Date, format="%m/%d/%Y", strict=False)
    return pl.coalesce([iso, us]).alias(col)


def parse_currency_expr(col: str) -> pl.Expr:
    """Convert a Fannie-style currency string ('$1,234.56' or '($x)') to Float64.

    Real-file currency cols are formatted with $, comma thousand-separators, and
    parens for negatives. The sample uses bare numbers, so this matters only on
    the full file.
    """
    return (
        pl.col(col)
        .str.replace_all("(", "-", literal=True)
        .str.replace_all(")", "", literal=True)
        .str.replace_all("$", "", literal=True)
        .str.replace_all(",", "", literal=True)
        .cast(pl.Float64, strict=False)
        .alias(col)
    )


# Columns formatted as currency strings in the real CSV.
CURRENCY_COLS = {
    "Loan Acquisition UPB",
    "Original UPB",
    "Lifetime Net Credit Loss Amount",
    "UPB - Current",
    "Delinquency UPB",
    "Foreclosure Value",
    "Sale Price",
    "Default Amount",
}


def is_distressed_expr(
    liq_code_col: str = "Liquidation/Prepayment Code",
    credit_event_col: str = "Credit Event Type",
) -> pl.Expr:
    """Polars boolean expression for the locked distress definition."""
    return (
        pl.col(liq_code_col).is_in(list(DISTRESS_LIQ_CODES))
        | (pl.col(credit_event_col) == "REO")
    ).alias("is_distressed")


# Column-name constants (the sample header has a stray leading space on
# ' Affordable Housing Type'; we leave the rename to the CSV reader to handle).
COL_LOAN_NO = "Loan Number"
COL_ACQ_DATE = "Acquisition Date"
COL_NOTE_DATE = "Note Date"
COL_ACQ_UPB = "Loan Acquisition UPB"
COL_ORIG_UPB = "Original UPB"
COL_UW_DSCR = "Underwritten DSCR"
COL_ACQ_LTV = "Loan Acquisition LTV"
COL_MSA = "Metropolitan Statistical Area"
COL_PROP_TYPE = "Specific Property Type"
COL_LIQ_CODE = "Liquidation/Prepayment Code"
COL_LIQ_DATE = "Liquidation/Prepayment Date"
COL_CREDIT_EVENT_DATE = "Credit Event Date"
COL_CREDIT_EVENT_TYPE = "Credit Event Type"
COL_NET_LOSS = "Lifetime Net Credit Loss Amount"
COL_EVER_60 = "Loan Ever 60+ Days Delinquent"
COL_UPB_CURRENT = "UPB - Current"
COL_REPORT_DATE = "Reporting Period Date"
COL_PAY_STATUS = "Loan Payment Status"
COL_SDQ = "SDQ Indicator"
COL_DQ_UPB = "Delinquency UPB"
COL_AMORT_TYPE = "Amortization Type"
COL_AMORT_TERM = "Amortization Term"
COL_ORIG_RATE = "Original Interest Rate"
COL_LOAN_PRODUCT = "Loan Product Type"
COL_LOSS_SHARING = "Loss Sharing Type"

# Derived (post-adjustment) column names — populated by scripts/02_apply_adjustments.py
COL_DSC_PERIOD = "dsc_period"
COL_REVISED_DSCR = "revised_dsc"
COL_ADJUSTED_LOSS = "adjusted_loss"


# ---------------------------------------------------------------------------
# Adjustment functions — DSC revision & loss-sharing gross-up
# ---------------------------------------------------------------------------
# Both adjustments come from the institution's policy file
# `adjustment_functions.txt`. They are pure-Python (pandas/numpy_financial)
# rather than polars because the DSC calc needs npf.pmt and the loss
# adjustment needs branching on a string column — both are easier and equally
# fast at the loan-master grain (~72k rows, one-time).

# DSC period boundaries — these reflect changes in how Fannie Mae reported
# Underwritten DSCR over time (per institution policy).
_DSC_PERIOD_1_END = _dt.date(2012, 2, 29)
_DSC_PERIOD_2_END = _dt.date(2017, 11, 30)


def dsc_period(note_date) -> int | None:
    """Return 1/2/3 for the DSC reporting regime of a given Note Date.

    Period 1: ≤ 2012-02-29 — earliest DSCR conventions, no adjustment.
    Period 2: 2012-03-01 → 2017-11-30 — adjust IO loans on DUS/Non-DUS products.
    Period 3: > 2017-11-30 — adjust only pure 'Interest Only/Balloon' loans.

    Returns None if the date is missing/NaT — caller should treat as period 1.
    """
    if note_date is None:
        return None
    # Accept datetime, date, pandas.Timestamp, np.datetime64.
    try:
        d = note_date.date() if hasattr(note_date, "date") else note_date
    except (AttributeError, TypeError):
        return None
    if d <= _DSC_PERIOD_1_END:
        return 1
    if d <= _DSC_PERIOD_2_END:
        return 2
    return 3


def dsc_pi(rate_pct, am_type, am_term, amount) -> float:
    """Monthly amortizing P&I payment for DSC revision.

    For Interest Only/Balloon loans, assume a 30-year (360-month) amortization
    proxy (per institution policy). For all other loans, use the actual
    Amortization Term. Returns NaN if any input is missing or invalid.
    """
    import numpy_financial as npf

    if rate_pct is None or am_term is None or amount is None:
        return float("nan")
    try:
        if _math.isnan(rate_pct) or _math.isnan(amount):
            return float("nan")
    except (TypeError, ValueError):
        return float("nan")
    term = 360 if am_type == "Interest Only/Balloon" else am_term
    try:
        if _math.isnan(term) or term <= 0:
            return float("nan")
    except (TypeError, ValueError):
        return float("nan")
    monthly_rate = rate_pct / 1200.0
    try:
        return abs(npf.pmt(monthly_rate, int(term), amount))
    except Exception:
        return float("nan")


# Amortization types whose payment definitions differ in periods 2 and 3
# (per institution policy in adjustment_functions.txt).
_PERIOD_2_IO_TYPES = {"Interest Only/Balloon", "Interest Only/Amortizing/Balloon"}
_PERIOD_3_IO_TYPES = {"Interest Only/Balloon"}
_PERIOD_2_PRODUCTS = {"DUS", "Non-DUS"}


def revised_dsc_value(period, am_type, loan_product, adj_dsc, uw_dsc) -> float:
    """Decide whether to keep the original UW DSCR or use the recomputed value.

    Per policy:
      - Period 2 + IO/Balloon or IO/Amort/Balloon + DUS/Non-DUS → use adjusted
      - Period 3 + IO/Balloon                                   → use adjusted
      - Anything else                                           → use original UW DSCR
    """
    if period == 2 and am_type in _PERIOD_2_IO_TYPES and loan_product in _PERIOD_2_PRODUCTS:
        return adj_dsc
    if period == 3 and am_type in _PERIOD_3_IO_TYPES:
        return adj_dsc
    return uw_dsc


# Loss-sharing gross-up multipliers (1 / Fannie Mae's share).
# Per institution policy in adjustment_functions.txt.
_LOSS_SHARING_DIVISORS = {
    "Pari Passu": 0.66,
    "Standard DUS": 0.826,
}
# Blank Loss Sharing Type is mostly pre-2008 loans (per CLAUDE.md);
# institution policy uses 0.69 for these.
_LOSS_SHARING_BLANK_DIVISOR = 0.69


def adjust_loss(loss_amount, loss_sharing_type) -> float:
    """Gross up a Fannie-Mae net-of-loss-sharing loss to the lender's full exposure.

    Returns 0 for missing/negative losses (recoveries).
    For 'No Lender Loss Sharing' the loss is already gross to the lender — passes through.
    For blank Loss Sharing Type (mostly pre-2008), uses 0.69 per policy.
    """
    if loss_amount is None:
        return 0.0
    try:
        if _math.isnan(loss_amount):
            return 0.0
    except (TypeError, ValueError):
        return 0.0
    if loss_amount < 0:
        return 0.0
    # Treat NaN and empty string identically for the blank case.
    if loss_sharing_type is None or (isinstance(loss_sharing_type, float) and _math.isnan(loss_sharing_type)) or loss_sharing_type == "":
        return loss_amount / _LOSS_SHARING_BLANK_DIVISOR
    if loss_sharing_type in _LOSS_SHARING_DIVISORS:
        return loss_amount / _LOSS_SHARING_DIVISORS[loss_sharing_type]
    # "No Lender Loss Sharing" and any other unknown values pass through.
    return loss_amount
