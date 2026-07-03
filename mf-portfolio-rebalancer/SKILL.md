---
name: mf-portfolio-rebalancer
description: Review and rebalance an Indian mutual fund SIP portfolio (Mid-risk or Growth profile targeting 15% stretch CAGR, uncapped upside), using live fund data to evaluate holdings, benchmark against category/index/FD rates, track invested-vs-target progress, and produce a modified holdings sheet with buy/hold/switch/exit actions. Keeps a learnings log across runs. Use whenever the user shares MF holdings or asks about their portfolio and wants it reviewed, rebalanced, or checked for underperformers — e.g. "review my mutual funds," "rebalance my portfolio," "should I switch this fund," "help me pick a new SIP fund," "how do I beat FD returns," "design a portfolio for 15% CAGR," "am I on track," or "what date should I run my SIP." Always fetch NAV/returns/expense/benchmark/FD data live, never from memory, since these change often and stale data leads to bad advice.
---

# Mutual Fund Portfolio Reviewer & Rebalancer

## Why this exists

Fund rankings, expense ratios, and exit-load rules change often enough that anything memorized from training is likely stale. This skill's entire value is in pulling live data for every fund it touches — current holdings and any candidate replacement — before saying anything about quality. Never assert a fund is "good" or "bad" from memory; always fetch first.

This skill supports two risk profiles, both defined in `references/allocation_model.md`: **Mid-risk** (diversified equity core, meaningful debt ballast, smoother ride) and **Growth** (75-85% equity, tilted toward mid/small-cap, aimed at a long-run 8-12%+ average for someone with a long horizon who's explicitly said they want to beat FD-type returns and can tolerate bigger drawdowns to get there). Default to Mid-risk unless the user has stated a return target, a "beat FD" framing, or an explicit high-risk-tolerance/long-horizon preference — confirm which profile applies before building or reviewing a portfolio, since the two carry very different volatility. Both assume a **monthly SIP** (default ~₹50,000/month, but read the actual amount from the user's sheet/instructions if given).

## Inputs and outputs

**Input**: an Excel/CSV sheet of current mutual fund holdings. Columns vary, but typically include some subset of: fund name, folio number, units, average NAV / invested amount, current value, SIP amount, SIP start date, plan type (Direct/Regular). If the user hasn't attached a sheet, ask for one — don't invent holdings.

**Output**: the same sheet, preserved and extended (not replaced) with a rebalancing recommendation per row plus new candidate-fund rows if applicable. See "Output sheet format" below. Read `references/../xlsx` skill conventions for how to build the file — use openpyxl, keep the user's original columns and formatting, add columns on the right.

## Workflow

Work through these phases in order. Phase 2 and 3 are where most of the tool calls happen and are the best candidates for parallelizing across sub-agents (see "Parallelizing with sub-agents" below) — each fund's research is independent of the others.

### Phase 0 — Load and understand the current portfolio

1. Read `references/learnings_log.md` first. It's this skill's memory across past runs — prior surprises, backtest results, and rules-of-thumb that graduated from one-off observations into permanent guidance. Let it inform judgment calls in this run rather than starting from a blank slate every time.
2. Read the input sheet (pandas/openpyxl per the `xlsx` skill). Identify each distinct fund, its category if inferable from the name, invested amount, current value, units, and SIP details.
3. Note the total monthly SIP outlay and how it's currently split across funds. If the user gave a target monthly amount (default ₹50,000), that's the number to allocate across the rebalanced portfolio, not necessarily today's SIP total.
4. Flag anything you can't parse confidently (merged cells, ambiguous fund names, multiple folios for the same fund) rather than guessing.

### Phase 1 — Resolve funds to live data sources

For every distinct fund in the sheet, and later for every candidate replacement fund, resolve it to a live identifier before pulling data:

- If INDmoney mutual-fund tools are connected (names like `lookup_ind_keys`, `get_mf_funds_details`, `get_mf_by_category`, `mf_sips` — the exact tool prefix is session-specific, e.g. `mcp__<id>__lookup_ind_keys`, so use ToolSearch with keywords like "mutual fund" / "lookup_ind_keys" / "mf" if they aren't already loaded), use `lookup_ind_keys` with `filter_type: "MF"` to resolve fund names to `ind_key`s, then `get_mf_funds_details` for NAV, returns (1Y/3Y/5Y), expense ratio, AUM, benchmark name, and `ind_ranking`. Pass `includes: ["fund_performance", "asset_allocation"]` (add `"holdings"` or `"sector_allocation"` only if you need portfolio overlap detail — the payload is large).
- `get_mf_by_category` is how you find the current best-in-class candidates for a category (e.g. `flexi-cap`, `corporate-bond`, `large-mid-cap`) sorted by `returns_3yr` or `returns_5yr`. Keep `size` small (3-5) and read one category at a time — large multi-category pulls can exceed output limits.
- If INDmoney tools aren't available or a fund isn't found there, fall back to WebSearch against AMFI, Value Research, Morningstar India, or the fund's own factsheet for current NAV, trailing returns, expense ratio, and exit load. Cite what you find.
- Never answer from memory — a fund that was a category topper two years ago may be a laggard now, and expense ratios were cut across the industry in the 2026 TER overhaul (see `references/tax_and_cost_rules.md`).
- For routine reviews, INDmoney + mfapi.in is enough. For close calls, a meaningful switch/exit decision, or a deeper look the user asked for, `references/data_sources.md` catalogues additional sources (Value Research, Morningstar India, AMFI factsheets, portfolio overlap tools) and factors (Sharpe/Sortino ratio, downside capture, fund manager tenure, portfolio turnover, concentration, rolling-return consistency) worth pulling in.

### Phase 2 — Evaluate each current holding

For every fund currently held, build a short evaluation using live data. See `references/evaluation_and_benchmarking.md` for the full methodology; in short, for each fund capture:

- Trailing returns (1Y/3Y/5Y) vs. its own benchmark and vs. category average/best/worst (`fund_performance` block gives you all of this in one call).
- Category rank and INDmoney's `ind_ranking` (performance, cost, risk, total score) if available, else derive a rough view from returns + expense ratio + AUM trend.
- Current expense ratio and whether it's a Direct or Regular plan — a Regular-plan holding is worth flagging even if performance is fine, since Direct-plan switching is close to free upside.
- Category/style drift: does the fund still invest the way its name/mandate implies (check `asset_allocation`), or has it drifted (e.g., a "large cap" fund that's now 30% mid/small cap)?

Don't just look at the top-ranked fund in a category and declare everything else bad — evaluate each holding on its own merits (consistency across time periods, downside capture in the worst 6M/1Y window, category rank trend) before recommending a change. A consistently-good #4 fund with a small tax cost to exit is often worse to switch than to hold.

### Phase 3 — Build the target allocation and candidate universe

1. Apply the mid-risk target allocation in `references/allocation_model.md` to the user's total monthly SIP amount, producing a target ₹ and % per category.
2. Compare current category weights (by current value, not just fund count) to the target. Flag categories that are overweight, underweight, or missing.
3. For underweight/missing categories, or for categories where the current holding screened poorly in Phase 2, pull 3-5 live candidates via `get_mf_by_category` and evaluate them the same way as Phase 2 (returns vs. benchmark/category, expense ratio, AUM, consistency — not just whoever is #1 this quarter, since chart-toppers are often reversion candidates).
4. If the portfolio has more funds than needed for the amount being invested (rule of thumb: a ₹50k/month mid-risk SIP rarely needs more than 5-7 funds — see the allocation reference for exact guidance) and multiple funds in the same category are highly overlapping, recommend consolidating into the stronger of the two rather than holding both.

### Phase 3.5 — Check invested amount and projection against target

Every review, regardless of profile, do this check explicitly rather than leaving it implicit:

1. Total up the actual invested amount (sum of all SIP contributions to date, from the input sheet) and the current portfolio value.
2. Compute the realized XIRR to date (use the SIP cashflow dates and amounts plus current value — same method as the backtests in `learnings_log.md`).
3. Compare that XIRR against the profile's target: for Growth, the stretch target is **15% CAGR, with no cap on upside** if the fund mix is genuinely delivering more — 15% is a bar to aim for, not a ceiling. For Mid-risk, compare against the FD rate (live, via WebSearch) as the floor and treat 8-12% as the reasonable band rather than a hard target.
4. State plainly where the portfolio stands relative to that bar — above, on track, or short — and why (a specific weak/strong category, a market-wide move, a genuinely underperforming fund). Don't round a shortfall up to "on track" to soften the message, and don't treat one weak window as a verdict either — check `learnings_log.md` for how the same portfolio's multi-year number compares, since a single 12-month snapshot is frequently misleading in either direction (see the 1-year vs 3-year divergence logged there).
5. Only if a shortfall is structural (traces to the allocation itself, not a market-wide rough patch that also hit the benchmark) and persists across multiple reviews, consider nudging weights toward the more aggressive end of the profile's ranges per `allocation_model.md` — not by chasing whatever category most recently outperformed.

### Phase 4 — Cost and tax impact of every proposed change

Before recommending any switch or exit, price it out — a recommendation that ignores exit load and tax can destroy more value than it creates. For each proposed switch/exit:

1. Determine holding period(s). SIP installments are separate lots (FIFO) — a fund held via SIP for 14 months has some lots that are long-term and some short-term. Use `scripts/sip_tax_lots.py` to classify lots by holding period if the sheet has a SIP start date and frequency.
2. Apply current tax rules from `references/tax_and_cost_rules.md` (equity vs. debt fund treatment differ significantly) to estimate the tax hit on redeeming each lot.
3. Check exit load — typically nil after 12 months for equity funds and nil always for liquid/overnight funds, but confirm per-fund since SEBI's 2025 exit-load cap change doesn't mean every AMC charges the same structure. Pull it from the fund's `get_mf_funds_details` data if present, or the factsheet/SID via WebSearch if not.
4. Compare that one-time cost (tax + exit load) against the ongoing benefit (expense ratio savings compounded, better expected returns) and estimate a rough payback period. As a rule of thumb, only recommend an outright switch if the one-time cost pays back within roughly 12-18 months of the expense/quality improvement; otherwise recommend either holding, or redirecting *future* SIP contributions to the better fund while leaving the existing corpus (a lower-friction way to rebalance that avoids realizing gains).
5. For funds recommended for a full exit, note whether a staggered redemption (over 2-3 months) makes sense to manage tax-bracket/exemption-limit timing (e.g., spreading LTCG realization across financial years to use the ₹1.25L equity LTCG exemption each year).

**Weigh tax and exit load as actual numbers, not as a reason to avoid selling on principle.** Two costs are in play whenever a lot is redeemed before 12 months, and they behave differently — don't lump them together:

- **Tax scales with the gain, not the amount moved.** STCG is 20% of *profit* on the units sold, so a lot with little embedded gain (or a loss) costs little or nothing to exit — and a loss can even be harvested to offset other gains. Only a lot sitting on a large unrealized gain makes the STCG bill meaningful. Compute the actual gain on the specific lots being sold (`scripts/sip_tax_lots.py` plus current NAV) rather than assuming tax is automatically a dealbreaker.
- **Exit load is a flat cut of the redemption value regardless of profit or loss**, so it's the harder-to-avoid cost of selling early — this is the one that matters even when a lot has barely gained.

A backtest run while building this skill (₹50k/month across this 5-fund portfolio, 12 real monthly installments using actual historical NAV data) illustrates why this distinction matters: forcing a full sell-and-rebalance back to exact target weights every month cost only ₹609 in tax + exit load over the year on ₹29,295 of total sales — because the average lot sold had barely 9% embedded gain, so the STCG piece was tiny (₹539); the flat exit load made up the rest (₹71). Small as that cost was, it still made the portfolio worse off than simply redirecting new SIP money toward underweight funds, because snapping back to exact target weights every month had no expected benefit to offset against — it was cosmetic tidying, not a trade with a real edge. The lesson isn't "avoid selling before 12 months" — it's: only sell early when the expected benefit of the specific trade (a genuinely underperforming fund, a meaningfully cheaper/better replacement, real cost-ratio savings) clearly exceeds the actual tax-on-gain plus exit load for those specific lots. Mechanical drift-correction on a fresh portfolio rarely clears that bar; a real conviction-driven switch often does, even in month 2.

### Phase 5 — SIP date recommendation

There's no statistically robust evidence that one calendar date consistently beats another for SIP returns — rupee-cost averaging works regardless of which day you pick, since you're buying at whatever NAV prints that day every month. Recommend a date based on practical mechanics instead:

- Pick a date a few days after the user's typical salary/income credit, so the SIP never bounces for insufficient funds (ask if not stated; a common safe default is the 5th-10th of the month).
- Avoid the very last 2-3 days of the month — some AMCs cut off same-day NAV processing near month-end, and bank auto-debit retries can push execution into the next month.
- If splitting a large monthly amount (like ₹50k) across several funds, stagger the SIP dates by 2-3 days across funds rather than firing all on the same date — this smooths out single-day NAV volatility slightly and avoids one big same-day debit.
- State this reasoning to the user rather than presenting a single "magic date," since the actual date choice matters far less than staying consistent and never pausing/missing a SIP.

### Phase 6 — Write the output sheet

Extend the original sheet (don't discard the user's data/formatting) with these additional columns:

| Column | Content |
|---|---|
| Category | Resolved fund category (e.g., flexi-cap, corporate bond) |
| Benchmark | Fund's declared benchmark index |
| 1Y / 3Y / 5Y Return | Live trailing returns |
| Category Rank | e.g. "3/24" from live data |
| Expense Ratio (Direct) | Current TER, flagged if holding is Regular plan |
| Recommended Action | Hold / Increase / Reduce / Exit / Switch to [Fund] / New |
| Rationale | 1-2 sentence why, referencing the live data point that drove it |
| Exit Load if Redeemed Today | % and ₹ estimate |
| Est. Tax if Redeemed Today | STCG/LTCG breakdown by lot, ₹ estimate |
| Switch Payback Period | For "Switch" rows only — months to recoup the tax+exit-load cost via lower expense ratio |
| New Target Monthly SIP (₹) | Rebalanced allocation across the whole sheet, summing to the user's total monthly SIP |

Add a summary section (either a second sheet or rows at the top) with: current vs. target category allocation, total invested amount, total portfolio value, realized XIRR to date, recommended SIP date(s), the total one-time tax+exit-load cost of implementing all recommendations, and a current FD rate (1-3 year tenure, live via WebSearch) shown next to the portfolio's trailing return/XIRR — so the user can see the actual FD-beat (or shortfall) rather than assume it. For the Growth profile, add the Phase 3.5 target check explicitly: XIRR vs. the 15% stretch target, stated as ahead/on-track/short with the reason why.

Also include a short "what diversification is doing for you" comparison: the blended portfolio's return over whatever period you can measure (live trailing returns, or a backtest if you build one) next to what a 100%-equity version of the same SIP would have returned. Diversification's payoff is period-dependent and easy to doubt in a strong bull run — showing the actual numbers (including years where a single-asset bet would have looked better) is more convincing than asserting "diversification is good," and keeps the user from chasing whichever fund/category just had a hot run.

### Phase 7 — Log this run's learnings

Before finishing, append a new dated entry to `references/learnings_log.md` per the format described in that file: what was reviewed, any data point that surprised relative to what the references currently assume, what was recommended and why, and anything worth checking on the next review. This is what makes the skill accumulate judgment across runs instead of re-deriving everything from scratch each time — don't skip it just because the run felt routine; even a "nothing unusual, portfolio on track" entry with the actual numbers is more useful to a future run than no entry at all. If something logged here has now shown up 2-3 times across entries, promote it into a permanent rule in SKILL.md or the relevant reference file rather than leaving it to accumulate in the log indefinitely.

## Parallelizing with sub-agents

Once Phase 0 has produced the list of current holdings and Phase 3 has identified which categories need candidate screening, spawn one sub-agent per fund (or per category-screening task) to do the live-data fetch + evaluation in parallel rather than working through them one at a time — this is both faster and keeps each sub-agent's context focused on one fund's data instead of the whole portfolio. Give each sub-agent: the fund name, what to look up (returns/benchmark/expense ratio/exit load/category peers), and ask it to report back a compact structured summary (2-4 sentences + key numbers) rather than raw tool output. Collect all summaries before moving to Phase 4, since tax/cost comparisons need the full picture.

## Reference files

- `references/learnings_log.md` — this skill's memory across runs. Read at Phase 0, append to at Phase 7. Contains real backtest results and rules-of-thumb that graduated from one-off observations into permanent guidance.
- `references/allocation_model.md` — Mid-risk and Growth target allocations by category, fund-count guidance, consolidation rules, and the 15% stretch-target discussion for Growth. Read before Phase 3.
- `references/data_sources.md` — additional fund-research sources (Value Research, Morningstar India, AMFI factsheets, portfolio overlap tools) and factors (Sharpe/Sortino, downside capture, manager tenure, portfolio turnover, concentration, rolling-return consistency) beyond the primary INDmoney/mfapi.in data. Read when a fund decision is a close call or the user wants a deeper look.
- `references/tax_and_cost_rules.md` — current India MF capital-gains tax, exit-load, and expense-ratio-cap rules with a "last verified" date. If today's date is more than ~2 months past that date, re-verify the numbers with a quick WebSearch before relying on them, since these rules change with Union Budgets and SEBI circulars.
- `references/evaluation_and_benchmarking.md` — full fund evaluation and benchmarking methodology. Read before Phase 2.
- `scripts/sip_tax_lots.py` — classifies SIP installments into STCG/LTCG buckets given start date, frequency, fund type, and evaluation date. Run with `--help` for usage.
