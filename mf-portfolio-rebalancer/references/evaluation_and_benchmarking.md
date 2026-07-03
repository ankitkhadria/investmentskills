# Fund evaluation and benchmarking methodology

Applies to every fund touched by the skill — current holdings in Phase 2 and candidate replacements in Phase 3. Use the same bar for both so the comparison is fair: a current holding shouldn't get a pass just because it's already owned, and a candidate shouldn't win just because it's #1 this quarter.

## What "evaluate" means here

For each fund, form a view across these dimensions rather than a single "good/bad" call:

1. **Return vs. benchmark** — is the fund beating its own declared benchmark (`benchmark_name` / `fund_performance.benchmark_returns`) over 1Y, 3Y, and 5Y? A fund that trails its benchmark on a 3Y+ basis after fees is a real red flag; a fund that's ahead of benchmark but behind category average is a milder one.
2. **Return vs. category** — `fund_performance.category_returns`, `category_rank`, `best_in_category`, `worst_in_category` give the full spread. A fund ranked 3/24 with modest benchmark outperformance is often a safer long-term hold than a fund ranked 1/24 driven by one hot sector bet — check `asset_allocation`/`sector_allocation` for concentration before crowning a topper.
3. **Consistency** — compare rank/return across 1Y, 3Y, and 5Y rather than any single window. A fund that's top-quartile in all three is much more trustworthy than one that's #1 on 1Y and bottom-half on 3Y.
4. **Cost** — expense ratio (Direct plan), and whether it's actually a Direct plan today. `ind_ranking.cost_rank`/`cost_score` if present. Two funds with similar returns but a 0.3-0.5pp expense ratio gap compound to a meaningfully different corpus over 10+ years.
5. **Risk profile fit** — `ind_ranking.risk_rank`/`risk_score` if present, plus the market-cap/sector breakdown in `asset_allocation`. Does the fund's actual portfolio match what a mid-risk investor would expect from its category label, or has it drifted into something riskier (style drift)?
6. **Size/liquidity** — AUM trend matters more for debt funds (very small or shrinking AUM can mean higher concentration/liquidity risk) than equity funds, but a sudden AUM spike (hot money) can also precede performance mean-reversion.

## "Consider all the picture, not just the top" — what this means in practice

When screening a category for candidates (Phase 3), don't just take the #1 fund by trailing return and stop there:

- Pull the top 3-5 by 3Y and 5Y returns (not 1Y alone — 1Y toppers are frequently a reversion trap) and compare them on the dimensions above.
- Check whether the #1 fund's edge comes from genuine consistency or from a concentrated bet that happened to pay off (large drawdown in `worst_in_category`, or heavy sector/stock concentration in `asset_allocation`/`sector_allocation`/`holdings`).
- A fund ranked 2nd or 3rd with a lower expense ratio, smoother return profile, and category-appropriate risk is very often the better real-world pick for someone running a long SIP, even though it's not the chart-topper.
- Same logic applies to the user's *existing* holdings — don't recommend exiting a fund just because a rival fund tops this quarter's chart; look for a durable, multi-period gap before recommending change.

## Benchmarking output

For every fund report at minimum: 1Y/3Y/5Y return, the same for its benchmark, the category average for the same periods, and its category rank. Present the comparison, don't just state a verdict — the user should be able to see the numbers that led to the recommendation.
