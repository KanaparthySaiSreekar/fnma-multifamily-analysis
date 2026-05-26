# Senior Management Presentation — Multifamily Market Expansion Decision

**Recommendation up front:** *Of the four candidate markets, we recommend
green-lighting **Indianapolis** as a clean entry, entering **Miami** and
**Salt Lake City** only with tightened DSCR floors that target the
specific structural risk we identified, and **deferring Atlanta** for at
least two more quarters of surveillance.*

> **All numbers reflect institution-policy adjustments** (per
> `adjustment_functions.txt`): DSCR is revised to a P&I-equivalent measure
> for Interest-Only loans; loss amounts are grossed up from Fannie Mae's
> net-of-loss-sharing reporting to the lender's full exposure.

All numbers below are sourced from Fannie Mae's Multifamily Loan Performance
Data (release 202512, 72,379 unique loans, 5.3M monthly observations).
Every number can be traced to a chart in the live dashboard or `out/data/view*.json`.

---

## How to use this document

- **15-minute version**: read Sections 1 → 4.
- **45-minute readout**: walk through Sections 1 → 6, opening the dashboard tab at each "→ DASHBOARD:" cue.
- **Pre-read for committee**: distribute Sections 1, 2, and 6 only.

Each section ends with **speaker notes (in italics)** — the contextual framing
to deliver verbally between numbers.

---

## 1 · The headline (one slide)

> **All three "growth" markets carry meaningful underwriting-risk concentration
> when measured against a P&I-equivalent DSCR standard. Only Indianapolis
> offers genuinely clean entry. Atlanta is in active deterioration and should
> wait.**

| Market | Recent growth | Current stress | Tail risk (adjusted) | Forward credit (revised DSCR) | Realized distress | Action |
|---|---:|---:|---:|---:|---:|---|
| **Atlanta** | **-30.8%** | **2.15%** peak DQ | **352 bps** GFC peak | 22.5% recent thin (revised) | **2.24%** of 2023 cohort | 🔴 **Defer** |
| **Miami** | +31.0% | 0.12% peak DQ | 96 bps GFC peak | **26.4%** recent thin (revised) | 0.0% | 🟡 **Enter with floors** |
| **Indianapolis** | +37.7% | 0.00% | 93 bps GFC peak | **9.2%** recent thin (revised) | 0.0% | 🟢 **Enter** |
| **Salt Lake City** | +148.5% | 0.00% | n/a (no GFC losses) | **47.9%** recent thin (revised) | 0.0% | 🟡 **Enter with floors** |

*National benchmarks: +23.3% growth · 0.62% peak DQ · 24 bps adjusted GFC peak · **22.5% recent thin DSCR (revised)** · 0.23% distress.*

*Speaker note: "Three things I want to call out before we go deeper. First, every number on this slide reflects our institution policy — we are not quoting Fannie Mae's raw numbers, we are quoting them through the lens our policy demands. Second, the DSCR adjustment materially changes the underwriting picture: under the FNMA-reported number, only Miami stood out. Under our P&I-equivalent measure, Salt Lake City is the highest-risk market for underwriting drift in the dataset. Third, only Indianapolis comes out clean across all five lenses — that's the easy yes."*

---

## 2 · Why this matters in dollars

Two questions senior management always asks: **"how much does this cost if we're wrong?"** and **"how much do we leave on the table if we're too conservative?"**

### Cost-of-being-wrong anchor (from GFC, adjusted to lender's full exposure)

The FNMA portfolio lost **$1.03 billion** (gross of loss-sharing) across **392 credit events** in 2008–2013. Atlanta alone accounted for **$135M / 40 events** — **13% of national losses from a market that today is 1.5% of national origination volume**. The 352 bps adjusted peak loss rate in Atlanta is the best available real-money calibration of its downturn tail.

For comparison, the unadjusted (Fannie net) number is **$802M** total / **$103.5M Atlanta**. The 27% gap is the share of GFC losses Fannie Mae's loss-sharing structure absorbed for the lender — the institution doesn't have that backstop, so we use the gross number.

### Opportunity sizing (last full year, FNMA UPB as market proxy)

In 2025, Fannie Mae acquired **$68.5B** of multifamily loans nationally:

- Atlanta: $1.06B (1.5% of national, **down 31% YoY** — the market is shrinking)
- Miami: $1.31B (1.9%, **+31% YoY**)
- Indianapolis: $0.32B (0.5%, **+38% YoY** — small but accelerating)
- Salt Lake City: $0.64B (0.9%, **+149% YoY** — emerging market dynamics)

*Speaker note: "The $1.03B GFC number is the one I want you to remember. That's what the lender lost — not Fannie Mae after their loss-sharing arrangement. That's the right framing for our committee because we don't have Fannie Mae's loss-sharing arrangement."*

---

## 3 · Market-by-market deep dives

### 🔴 Atlanta — Defer entry

**The case in one sentence:** Atlanta is the only market in the set with a **shrinking footprint, accelerating delinquency, the worst GFC tail by 3.7×, and realized distress in its most recent vintage.**

| Evidence | Number | What it means |
|---|---:|---|
| Origination UPB trend | $2.39B (2017) → **$1.06B (2025)**, -56% over 8 years | Market is structurally shrinking, not cyclically dipping |
| Last-2-year growth | **-30.8% CAGR (2024→25)** | Worst of any market; the only negative reading |
| Peak 60+ DQ (last 24 mo) | **2.15% in Oct 2025** | 3.5× the national peak (0.62%); still elevated at 1.75% in Dec 2025 |
| Peak 90+ DQ | **1.75% in Dec 2025** | Most recent month is the peak — cycle has not bottomed |
| GFC peak loss rate (**adjusted**) | **352 bps in 2012** | Worst of any focus market; 15× the national adjusted peak (24 bps); $135M lost across 40 events |
| Recent thin DSCR (revised, 3-yr avg) | 22.5% | In line with national (22.5%) — not Atlanta's standout problem |
| 2023 cohort distress | **2.24% of UPB already distressed (n=73 loans)** | Recent loans are already breaking — not a legacy issue |

**Recommendation:** **Defer for 2+ quarters** and re-evaluate when 90+ DQ shows two consecutive months of decline. The fact that the most recent month (Dec 2025) is still the cycle peak means we cannot yet price the bottom.

→ DASHBOARD: tabs 1, 2, 3, 5.

*Speaker note: "If you only remember one number from this slide, it should be 2.24% — that's the share of Atlanta loans originated in 2023 that are already in foreclosure, deed-in-lieu, or third-party-sale status. Two years in. Compare to the national 10-year rate of 0.23%. Whatever's happening in Atlanta is happening now, not after a future downturn."*

---

### 🟡 Miami — Enter with tightened underwriting

**The case in one sentence:** Strong growth and clean delinquency, but more than **a quarter of recent originations have revised DSCRs below the standard thin-coverage threshold** — and the 2025 vintage hits 50%.

| Evidence | Number | What it means |
|---|---:|---|
| Last-2-year growth | **+31.0% CAGR**, vs +12.7% pre-pandemic | Genuine post-COVID expansion — not just a recovery bounce |
| Peak 60+ DQ (last 24 mo) | 0.12% | Among the cleanest in the dataset |
| GFC peak loss rate (adjusted) | 96 bps in 2012 ($25M, 8 events) | Moderate tail — manageable, well below Atlanta's 352 bps |
| **Revised thin-DSCR share (3-yr avg)** | **26.4% of origination UPB** | **The market runs heavily on IO product**; nearly 1 in 4 dollars has revised DSCR < 1.2 |
| **Revised thin-DSCR share (2025 vintage)** | **50.2% of UPB (n=36 loans)** | **Half** of all 2025 Miami originations have revised DSCR < 1.2 |
| Revised thin-DSCR share (2024 vintage) | 7.7% | Variability is high — 2024 was actually clean |
| Realized distress (10 years) | 0.0% | The drift hasn't shown up in losses **yet** — but Atlanta's 2023 cohort suggests an 18-month-to-2-year lag |

**Recommendation:** **Enter, but cap exposure to loans with revised DSCR ≥ 1.25 and LTV ≤ 70%.** The market is structurally healthy at the macro level — the issue is *what's being underwritten in it*. The 50.2% 2025 vintage number is the signal that other lenders are stretching to win loans we should not chase. Our discipline is the differentiator.

→ DASHBOARD: tabs 1, 4. Show tab 5 to make the "no realized losses yet" point, then immediately reframe with tab 4's leading-indicator chart.

*Speaker note: "The 50.2% is the number that should make your hair stand up. Half of every dollar Fannie Mae acquired in Miami in 2025 was a loan where, when you put the property's net cash flow against a P&I-equivalent payment instead of the IO payment the underwriting actually contemplated, the coverage is below 1.2. That doesn't mean those loans default — most won't. It means we're entering a market where the marginal lender is being aggressive. We either accept that and pick our spots, or we don't enter. There's no middle ground that involves doing what everyone else is doing safely."*

---

### 🟢 Indianapolis — Enter

**The case in one sentence:** Small but accelerating, no current stress, lowest underwriting-drift signal of the four markets, low historical tail.

| Evidence | Number | What it means |
|---|---:|---|
| Last-2-year growth | **+37.7% CAGR**, vs -4.3% pre-pandemic | A reversal — pre-COVID this was a flat market; post-COVID it's emerged |
| 2025 origination UPB | $0.32B | Small absolute footprint — appropriate for a measured entry |
| Peak 60+ DQ (last 24 mo) | **0.0%** | No 60+ delinquency in any month |
| GFC peak loss rate (adjusted) | 93 bps in 2012 ($10.4M, 4 events) | Moderate, similar to Miami; manageable |
| **Revised thin-DSCR share (3-yr avg)** | **9.2%** | Lowest of any focus market — well below national 22.5% |
| Revised thin-DSCR share (2024, 2025) | 0%, 0% | Cleanest recent vintages in the dataset |
| Realized distress (10 years) | **0.0%** | No realized losses since 2016 |

**Recommendation:** **Enter without restriction beyond standard policy**, sized conservatively to reflect the small absolute market.

→ DASHBOARD: tabs 1, 4, 5 — short walkthrough, this market doesn't need defending.

*Speaker note: "Indianapolis is the easy yes. It's small — let's not pretend it's a major capital allocation — but the credit quality is clean across every lens we built, including the revised-DSCR view that flagged Miami and Salt Lake City. The only caveat is that any one loan represents a meaningful share of the market, so concentration limits should be tighter than for larger MSAs."*

---

### 🟡 Salt Lake City — **DOWNGRADED** to "enter with floors"

**The case in one sentence:** The fastest-growing market in the set, but the growth is being delivered through **interest-only loans where 62% of 2025 originations had revised DSCR below 1.2** — by far the highest concentration of underwriting risk in any of the four markets.

| Evidence | Number | What it means |
|---|---:|---|
| Last-2-year growth | **+148.5% CAGR** | The standout — origination volume more than doubled |
| 2025 origination UPB | $0.64B (up from $0.26B in 2024) | Real money, not just a base effect |
| Peak 60+ DQ (last 24 mo) | 0.0% | Clean on current performance |
| GFC peak loss rate | **No data** | 0 credit events in 2008–2013 — likely because Fannie Mae had minimal presence in this MSA then |
| **Revised thin-DSCR share (3-yr avg)** | **47.9%** | **Highest of any focus market** — and 2.1× the national average |
| **Revised thin-DSCR share (2025 vintage)** | **62.0% of UPB (n=20 loans)** | **The highest single-vintage thin-DSCR share in the dataset** |
| Realized distress (10 years) | 0.0% | Clean — but no downturn experience |

**Recommendation:** **Enter with the same DSCR ≥ 1.25 / LTV ≤ 70% floors as Miami**, and explicitly model this market against Miami's adjusted GFC tail (96 bps) when sizing reserves. The "+149% growth" headline is real; the credit composition behind it is concerning.

**Important methodology note**: the original (FNMA-reported UW DSCR) analysis showed 0% thin-DSCR in Salt Lake City — clean. The revised DSCR reveals that the growth is heavily IO product. **This is exactly the kind of risk the institution's DSC revision policy is designed to surface**, and ignoring it would defeat the purpose of having the policy.

→ DASHBOARD: tabs 1, 4. The contrast on tab 4 between Salt Lake City's clean line under unadjusted UW DSCR vs the orange line shooting to 62% under revised DSCR is the single most informative chart in this readout.

*Speaker note: "Salt Lake City is the market where our methodology earned its keep. Under raw FNMA reporting, the answer would have been 'this market is small but pristine — lean in cautiously.' Under our P&I-equivalent measure, we can see that 62 cents of every dollar acquired in 2025 in this market was on a loan structured so that the borrower's IO payment fits, but the eventual amortizing payment wouldn't. That's a defining feature of late-cycle growth, and we should respect it."*

---

## 4 · The synthesis: why these recommendations track together

The framework is **leading vs lagging indicators**:

```
Leading indicators (forward-looking)         Lagging indicators (backward-looking)
────────────────────────────────────         ───────────────────────────────────────
View 1: Origination growth (direction)        View 3: GFC peak loss (tail calibration)
View 4: Revised thin DSCR % at origination    View 5: Realized distress %
View 2: Current delinquency (in-flight)
```

**Two markets carry concentrated revised-thin-DSCR exposure right now**: Miami (50% of 2025 UPB) and Salt Lake City (62% of 2025 UPB). **Atlanta's 2.24% distress in its 2023 cohort** is the same kind of drift, 18 months further along the timeline. If we want a forward view of where Miami and SLC might be in 2027–28, look at Atlanta today.

The institutional value of this dataset — when read through our adjustment
policy — is that it lets us pre-position against credit cycles by watching
underwriting standards evolve in real time **on a coverage measure that
reflects how the loan will actually amortize**, not just react when losses hit.

*Speaker note: "The reason these four recommendations track together isn't market timing — it's that we have a consistent lens. We're saying: enter where revised DSCR is intact (Indianapolis), enter with discipline where it's drifting on a measure other lenders aren't applying (Miami, Salt Lake City), and defer where the drift has already become realized loss (Atlanta)."*

---

## 5 · What we are explicitly NOT recommending (and why)

| Tempting move | Why we're not making it |
|---|---|
| "Enter all four — they're growing nationally at +23%" | National growth masks per-market deterioration. Atlanta is shrinking inside a growing market. |
| "Skip Salt Lake City — too risky on revised DSCR" | The market is real ($640M in 2025 at +149%). With our DSCR ≥ 1.25 floor, we self-select away from the 62% thin-coverage segment and into the cleaner half. Abstaining wastes the opportunity. |
| "Apply the Miami floors to Indianapolis too, just in case" | Indianapolis's 9.2% revised thin-DSCR share is materially below the 22.5% national average. The market is genuinely cleaner — over-applying conservatism leaves yield on the table. |
| "Re-enter Atlanta now since pricing is dislocated" | Distressed pricing without a confirmed credit cycle bottom is how lenders get caught on the wrong side of a vintage. Two quarters of declining 90+ DQ is a small price for confidence. |
| "Use FNMA's reported UW DSCR — it's their authoritative number" | The FNMA UW DSCR uses IO payments for IO loans, which materially understates coverage stress. Our policy is to use a P&I-equivalent measure precisely so we don't lend on the optimistic interpretation. |

*Speaker note: "These are the easy counter-arguments. I want to address them directly because a recommendation that doesn't address its own counterfactual isn't worth presenting."*

---

## 6 · Decision asks (the slide that authorizes action)

We need three approvals from this committee:

1. **Open Indianapolis desk** for Q3 origination, with no DSCR/LTV overrides beyond standard policy. **Initial capital allocation: $150M** (≈ 50% of the market's 2025 FNMA volume — a defensible 'modest entrant' position).

2. **Open Miami and Salt Lake City desks** with the following enhanced credit policy:
   - Minimum **revised DSCR**: **1.25** (vs standard 1.20)
   - Maximum LTV: **70%** (vs standard 75%)
   - Quarterly review of the policy; if our acquired-cohort revised-thin-DSCR share trends down vs the market average, the floor can be relaxed.
   - **Initial capital allocation: $200M Miami, $150M Salt Lake City.**

3. **Add Atlanta to the surveillance watchlist** with an explicit re-evaluation trigger: two consecutive months of 90+ DQ decline at the FNMA-portfolio level for the Atlanta MSA. Re-present to this committee within 30 days of that trigger firing.

**Total Q3 capital ask: $500M across three markets.** This is sized for a measured entrance — not a market-making position. We are explicitly trading peak-of-cycle exposure for first-mover positioning when these markets stabilize.

*Speaker note: "Three asks, $500M total. The sizing is deliberate. We are not trying to be the biggest lender in any of these markets in year one — we're establishing presence with clean credit so we have the relationships when the cycle turns. The Atlanta watchlist is the most important governance ask; without an explicit re-trigger, this recommendation will drift."*

---

## Appendix A — Cross-reference index

Every quoted number in this script maps to a specific source in the project:

| Quoted number | Source | Where to verify |
|---|---|---|
| -30.8% CAGR (Atlanta 2024→25) | View 1 | `out/data/view1.json` → `cagr_table[1]` |
| $1.06B (Atlanta 2025 UPB) | View 1 | `out/data/view1.json` → `cagr_table[1]['2025 UPB']` |
| 2.15% peak 60+ DQ (Atlanta) | View 2 | `out/data/view2.json` → `peaks[1]` |
| **352 bps adjusted GFC peak (Atlanta 2012)** | View 3 | `out/data/view3.json` → `peaks[1]` |
| **$1.03B adjusted 6-yr GFC total (Overall)** | View 3 | `out/data/view3.json` → `peaks[0]` |
| **50.2% revised thin-DSCR (Miami 2025 vintage)** | View 4 | `out/data/view4.json` → `by_year['Miami']` for year 2025 |
| **62.0% revised thin-DSCR (Salt Lake City 2025 vintage)** | View 4 | `out/data/view4.json` → `by_year['Salt Lake City']` for year 2025 |
| **47.9% recent revised thin-DSCR (Salt Lake City 3-yr avg)** | Scorecard | `out/data/scorecard.json` → `rows[4]` |
| 2.24% distressed (Atlanta 2023 cohort) | View 5 | `out/data/view5.json` → `by_cohort['Atlanta']` for year 2023 |
| +148.5% CAGR (Salt Lake City) | View 1 | `out/data/view1.json` → `cagr_table[4]` |

If a number ever needs to be re-pulled, the dashboard tab serves as the auditable source for senior management.

---

## Appendix B — Caveats to disclose

Hand-wave-able but worth flagging if asked:

1. **Right-censoring.** The 2023–2025 cohort distress numbers are floors. The Atlanta 2.24% is *already* alarming; the final number for that vintage will be higher.
2. **Salt Lake City GFC blank.** Absence of evidence, not evidence of absence. We model SLC tail-risk with Miami's adjusted 96 bps as a proxy.
3. **FNMA portfolio ≠ total market.** Fannie Mae captures ~40% of multifamily originations nationally; the directional signal is reliable, but absolute volumes understate the addressable market.
4. **Quarterly refresh rewrites history.** Acquisition rows and lifetime loss amounts can change between Fannie Mae releases. This deck uses the 202512 release; the next refresh (~April 2026) should be re-run before any subsequent committee.
5. **Adjustment policy boundaries**. Two implementation choices in `adjustment_functions.txt` are worth confirming with the policy owner before formal sign-off:
   - **Period 3 DSC revision** only applies to "Interest Only/Balloon" loans, leaving 14,003 "Interest Only/Amortizing/Balloon" loans unadjusted. If the intent was to cover all IO loans in period 3, this is a meaningful omission.
   - **"Full Lender Loss"** loss-sharing type (1 loan, $3M) is not explicitly handled and currently passes through as-is. Probably correct, worth confirming.
6. **Note Date** used for DSC period boundary. Acquisition Date is an alternative — produces materially identical results in spot-checks, but should be locked formally.

---

## Appendix C — Comparison: adjusted vs unadjusted (for the curious)

| Metric | Unadjusted (FNMA net) | Adjusted (per policy) | Δ |
|---|---:|---:|---:|
| Overall GFC peak loss rate | 19 bps | 24 bps | +26% |
| Atlanta GFC peak loss rate | 261 bps | 352 bps | +35% |
| 6-yr GFC total loss | $802M | $1.03B | +28% |
| Overall recent thin-DSCR (3-yr avg) | 2.0% | 22.5% | **+1,025%** |
| Miami 2025 thin-DSCR | 3.4% | 50.2% | **+1,376%** |
| Salt Lake City 2025 thin-DSCR | 0.0% | 62.0% | (new signal) |

The loss adjustment is a moderate (~25-35%) gross-up. The DSCR adjustment is an order-of-magnitude shift, because most recent vintages are heavily IO product and the FNMA UW DSCR systematically understates coverage on those.

*This document is generated from `analysis_fnma.ipynb` and the JSON files in
`out/data/`. To regenerate after a data refresh or policy change, see
`docs/HOW_TO_MAKE_CHANGES.md`.*
