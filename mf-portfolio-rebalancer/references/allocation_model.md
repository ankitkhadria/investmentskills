# Allocation models: Mid-risk and Growth

Two profiles are defined below. Ask (or infer from prior conversation) which one applies before building or reviewing a portfolio — the two produce meaningfully different volatility and drawdown exposure, and defaulting to the wrong one is a bigger error than getting any single fund pick wrong.

- **Mid-risk**: the investor wants equity-driven growth but with a real ballast, and isn't trying to beat every possible benchmark — smoother ride is worth some upside given up.
- **Growth**: the investor has explicitly said something like "beat FD," "target 8-12%+," "I have a long horizon and can tolerate bigger swings," or otherwise signaled they want more of the long-run equity premium and are prepared to sit through rougher years to get it. Confirm horizon is genuinely long (7-10+ years) before recommending this profile — it is a poor fit for money needed within 3-5 years.

**Neither profile, nor any allocation, "beats any market condition."** Every equity-heavy design will have flat or negative years — that's not a design flaw to engineer away, it's the mechanism by which equities pay more than a fixed deposit over time. What separates a reasonable design from a bad one is whether the *long-run average*, measured honestly over rolling multi-year windows and net of costs and tax, clears the target — not whether every single year does.

## Mid-risk: target category weights (as % of total invested + monthly SIP)

| Sleeve | Weight | Category candidates |
|---|---|---|
| Core diversified equity | 35-40% | flexi-cap, multi-cap, large-mid-cap |
| Large cap anchor | 10-15% | large-cap, nifty-50/index-funds (large-cap-index-funds) |
| Mid/small cap satellite | 10-15% combined, cap mid-cap alone at ≤10% and small-cap alone at ≤5% | mid-cap, small-cap |
| Debt / ballast | 25-30% | corporate-bond, short-duration, banking-psu, dynamic-bond |
| Diversifier (optional) | 0-10% | sector-precious-metals (gold), multi-asset-allocation, equity-savings, arbitrage-fund |

Notes:
- Do not let mid-cap + small-cap exceed ~20-25% combined for a mid-risk profile — that's where "mid risk" tips into "high risk."
- ELSS (elss-tax-savings) only belongs in the mix if the user wants the Section 80C tax deduction and is fine with the 3-year lock-in; don't add it just because it screens well.
- Sector/thematic funds (sector-technology, sector-healthcare, sector-energy, sector-fmcg, sector-financial-services) are not part of the default mid-risk core — flag any existing thematic holding as a candidate for trimming unless the user has explicitly asked for a satellite tactical sleeve.

## Growth: target category weights (as % of total invested + monthly SIP)

| Sleeve | Weight | Category candidates |
|---|---|---|
| Core diversified equity | 25-30% | flexi-cap, multi-cap |
| Mid cap | 18-22% | mid-cap |
| Small cap | 12-18% | small-cap |
| Large cap / index | 12-18% | large-cap, nifty-50/large-cap-index-funds |
| Debt (cushion, not return driver) | 10-15% | corporate-bond, short-duration |
| Gold (crash-hedge diversifier) | 5-10% | sector-precious-metals |

This runs 75-85% equity. It is not "mid risk with extra steps" — it will have materially larger drawdowns in a bad year, and the debt/gold sleeve here exists to give the rebalancing/SIP-redirect logic in SKILL.md some dry powder and to blunt the worst of a crash, not to smooth returns into something FD-like.

**On the return target:** treat **15% CAGR as the stretch target to aim for, with no ceiling on upside if the numbers get there — but not a guarantee for any single year.** This is deliberately more ambitious than "just beat FD" (~6.5-7.5% as of mid-2026): FD is the floor to clear, 15% is what to actually aim for, and anything between the two is progress rather than failure. Ground this in real numbers rather than hope — a 36-month real backtest of the growth weights above (Jul 2023-Jun 2026, actual historical NAV data) returned an XIRR of 11.08%, useful but short of 15%; over that same window, single-category bets ranged from 3.8% (100% Nifty 50) to 36.3% (100% gold), with mid-cap alone at 13.3% and small-cap alone at 11.9%. That spread shows 15%+ is achievable in a strong window (and was exceeded by some categories), but not something any diversified blend should be assumed to hit every period — see `learnings_log.md` for the full backtest detail.

Practical implications for chasing this target without abandoning sound risk management:
- Within the weight ranges above, leaning toward the upper bound of mid-cap/small-cap and the lower bound of debt/gold raises the portfolio's expected long-run average (at the cost of larger drawdowns in bad years) — this is a legitimate lever when the user has explicitly signed up for it, unlike chasing whichever single category most recently outperformed (that's the "consider all the picture, not just the top" mistake `evaluation_and_benchmarking.md` already warns against).
- Continuing the SIP through flat/down periods is still the single biggest lever for actually realizing the long-run number — those months buy the most units per rupee, and skipping them (pausing, panic-selling) is what most damages realized returns relative to what the category's own history would suggest was possible.
- If a review finds the portfolio's trailing/backtested return has undershot 15% for multiple consecutive reviews *and* the shortfall traces to a structural allocation issue (not just a market-wide rough patch that also hit the benchmark), that's a legitimate trigger to nudge the mix toward the more aggressive end of the ranges above — log the reasoning in `learnings_log.md` either way.

## Comparing against FD when reviewing either profile

Whenever reviewing a portfolio under either profile, pull a current FD rate (1-3 year tenure, a large bank, live via WebSearch — don't use a remembered figure, rates move) and show it alongside the portfolio's trailing return and XIRR in the output sheet's summary section. This keeps the comparison the user actually cares about ("am I beating what a guaranteed deposit would have paid me") explicit and current, rather than implied.

## Fund count guidance

For a ₹50,000/month SIP (and a portfolio of broadly similar size), 5-7 funds is usually enough to hit the target allocation above without excessive overlap or tracking burden:

- 1 core flexi-cap/multi-cap fund
- 1 large-cap or index fund
- 1 mid-cap fund (and a small-cap fund only if the satellite sleeve is split)
- 1-2 debt funds (e.g., one corporate bond, one short-duration or dynamic bond for laddering)
- 1 optional diversifier (gold or multi-asset)

Scale fund count with SIP size, not the other way around — someone running ₹15,000/month rarely needs 7 funds; someone running ₹1,00,000+/month can reasonably split debt or the equity core across two funds for issuer/strategy diversification. Use judgment; don't force the count.

## When to consolidate

Recommend consolidating two holdings into one when **both** are true:
1. They sit in the same category (or their portfolios overlap heavily — check `holdings`/`sector_allocation` if available) — e.g., two flexi-cap funds, or a large-cap fund and a large-cap index fund with near-identical top holdings.
2. One is clearly and consistently weaker across multiple periods (not just the trailing 1Y, which is noisy) — worse 3Y/5Y category rank, worse expense ratio, or worse downside capture.

Prefer consolidating into the stronger fund via redirecting future SIPs first, and only recommend redeeming the weaker holding outright once the Phase 4 tax/exit-load math (in SKILL.md) says it pays back reasonably fast.

## Rebalancing trigger

Don't recommend re-shuffling a portfolio that's only mildly off-target. A reasonable trigger: flag a category for rebalancing action if its current weight is more than ~7-8 percentage points away from its target weight, or if a specific fund has fallen to the bottom quartile of its category on a 3Y basis. Small drifts (a few points) are normal and don't need trading.
