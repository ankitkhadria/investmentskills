# Data sources and evaluation factors

The INDmoney live tools (when connected) and mfapi.in (public AMFI NAV mirror, no auth needed) are the primary sources this skill relies on — they're fast, structured, and were verified working during this skill's development. But they don't cover everything worth checking. This file catalogues additional sources and the specific factors they're good for, so a review can go beyond "return and expense ratio" when the fund count or stakes justify it.

## Source hierarchy (use in this order)

1. **INDmoney live tools** (`lookup_ind_keys`, `get_mf_funds_details`, `get_mf_by_category`, `mf_sips`) — primary source for NAV, trailing returns, expense ratio, category rank, benchmark comparison, basic asset allocation. Fast and structured; use first whenever available.
2. **AMFI (amfiindia.com)** — the regulatory ground truth. Use for official factsheets (fund manager name/tenure, portfolio turnover ratio for equity funds, monthly portfolio disclosure), and as the authoritative source if INDmoney data looks stale or disputed. `amfiindia.com/online-center/download-factsheets` links to each AMC's factsheet.
3. **mfapi.in** (`api.mfapi.in/mf/{schemeCode}`, public mirror of AMFI NAV data) — full historical daily NAV per scheme, useful for backtests since INDmoney's tools expose trailing-period returns (1Y/3Y/5Y) but not a full daily series. `api.mfapi.in/mf/search?q=<name>` resolves a fund name to its scheme code.
4. **Value Research Online** (valueresearchonline.com) — Sharpe ratio, Sortino ratio, Alpha, Beta, Standard Deviation, R-squared, and a qualitative risk grade per fund, plus category-relative rankings. Good second opinion on risk-adjusted return, not just raw return. Requires WebFetch/browsing since it's not an API — use when a fund's risk profile is genuinely in question, not for every routine review.
5. **Morningstar India** (morningstar.in) — star ratings computed from risk-adjusted returns over 3/5/10-year periods (weighted by how much of that history exists), plus portfolio composition and fund manager details. Their star rating methodology explicitly bakes in volatility, not just return, which makes it a useful cross-check against a fund that looks great on raw trailing return alone.
6. **Portfolio overlap tools** (PrimeInvestor, 1Finance's portfolio review tool, Dezerv, Novelty Wealth) — check overlap between two funds' actual stock holdings, not just category label. Use when deciding whether two funds in the same or adjacent category are genuinely diversifying or just duplicating each other (ties into the consolidation logic in `allocation_model.md`). These are interactive web tools, not APIs — use WebFetch/browser tools and treat as best-effort, not a routine per-fund check.
7. **AMC's own factsheet/SID/KIM** (the fund house's website) — the definitive source for exact exit-load schedules, since AMFI/aggregator sites sometimes lag or simplify these. Check directly whenever a specific exit-load number matters for a redemption decision (Phase 4 tax/cost calc in SKILL.md).

## Additional evaluation factors worth pulling in (beyond return, benchmark, expense ratio, category rank)

These aren't part of every review — reach for them when a fund is a close call, a candidate for a meaningful switch, or when the user asks for a deeper look:

- **Sharpe ratio** — return earned per unit of total risk (volatility) taken. Higher is better at the same return level; two funds with similar returns but very different Sharpe ratios aren't equally good picks.
- **Sortino ratio** — like Sharpe but only penalizes downside volatility, not all volatility. More relevant than Sharpe for someone who cares about drawdowns specifically rather than volatility in general (upside volatility isn't something investors mind).
- **Downside capture ratio** — how much of the benchmark's decline a fund captured during down periods. A fund with downside capture meaningfully below 100% is doing real work cushioning drawdowns; one above 100% is amplifying them.
- **Alpha / Beta** — Beta is sensitivity to the benchmark's moves (>1 means more volatile than the index, <1 means less); Alpha is the return earned beyond what Beta alone would predict. A high-Beta fund isn't automatically bad, but it should come with a correspondingly higher return to justify the extra sensitivity.
- **Fund manager tenure** — from the AMC factsheet. A fund's strong historical numbers matter less if the manager who built that track record has since left; check tenure against the return history being cited.
- **Portfolio turnover ratio** — higher turnover means more churn (and often more transaction cost drag and higher realized short-term gains passed through), relevant for a fund marketed as "long-term" that's actually trading frequently.
- **Concentration** (top-10 holdings %, sector concentration) — from the factsheet's monthly portfolio disclosure. Two funds in the same category can have very different concentration; higher concentration means more idiosyncratic (single-stock/sector) risk, which matters for the risk-profile fit check in `evaluation_and_benchmarking.md`.
- **Rolling-return consistency** — the % of rolling 3-year periods where a fund beat its category/benchmark, not just its current single-window return. A fund that's inconsistently brilliant is a different (riskier) bet than one that's reliably good.

## When to actually go beyond the primary sources

Don't fetch all of the above for every fund in every review — it's expensive in time and mostly redundant with what INDmoney already surfaces (return, expense ratio, category rank, basic ind_ranking risk/cost/performance scores). Reach for the additional sources when:
- Two candidates are close enough on the primary metrics that a tie-breaker matters (Sharpe/Sortino/downside capture).
- A recommendation involves a meaningful switch or exit and the exact exit-load figure needs to be certain, not approximate (AMC factsheet/SID).
- The user is deciding between two similar-category funds and wants to know if they're actually diversifying each other (portfolio overlap tool).
- A fund's return looks disconnected from what its `ind_ranking` risk/cost scores would suggest, worth a second opinion (Value Research/Morningstar).
