# India mutual fund tax, exit-load, and expense-ratio rules

**Last verified: July 2026 (via live web search).** These rules follow Union Budget announcements and SEBI circulars and change periodically — if the current session date is more than ~2 months past this "last verified" date, re-verify with a quick WebSearch (e.g. "mutual fund LTCG STCG tax rate India [current year]", "SEBI mutual fund exit load rules [current year]") before relying on the numbers below, and update this file with what you find.

## Capital gains tax

### Equity-oriented mutual funds (≥65% equity allocation)
- **Short-term (held ≤ 12 months):** STCG taxed at a flat **20%**.
- **Long-term (held > 12 months):** LTCG taxed at **12.5%** on gains **above ₹1,25,000 per financial year** (the exemption is an annual aggregate across all equity LTCG, not per fund). Gains up to ₹1.25L/year are tax-free.
- These rates apply to transfers on or after 23 July 2024 (Budget 2024 change from the earlier 10%/15% regime); Budget 2025 made no further change for FY 2025-26.

### Debt-oriented mutual funds (units purchased on or after 1 April 2023)
- **No LTCG/STCG distinction regardless of holding period** — all gains are taxed at the investor's **income tax slab rate**. There is no indexation benefit and no separate "long-term" concession for these units. This makes holding-period timing tax-irrelevant for debt funds bought after that date (it still matters for exit load — see below).
- Units bought before 1 April 2023 may still fall under the older indexation-based LTCG regime — check purchase date carefully before assuming slab-rate treatment.

### Gold funds / Gold ETFs (FY 2025-26 onward)
- Short-term (≤12 months): slab rate. Long-term (>12 months): **12.5%**, but note the ₹1.25L equity exemption does **not** apply to gold fund/ETF gains.

### SIP lots are FIFO and independently dated
Every SIP installment is a separate purchase for tax purposes. A SIP running 14 months has some units past the 12-month long-term threshold and some still short-term — never treat a SIP holding as a single lot when estimating tax on a partial or full redemption. Use `scripts/sip_tax_lots.py` to bucket installments correctly.

### Practical planning note
Because the ₹1.25L equity LTCG exemption resets every financial year, staggering a large exit across two financial years (e.g., part in March, part in April) can meaningfully reduce the tax bill versus redeeming everything at once — worth flagging when recommending a full exit above that threshold.

## Exit load

- SEBI capped the maximum permissible exit load at **3%** (reduced from 5%) via a September 2025 change, and withdrew the additional 0.05% exit load that had applied since 2018.
- Typical structures in practice (always confirm per-fund via the SID/factsheet, since AMCs set their own within the cap):
  - **Equity funds:** commonly **1% if redeemed within 12 months**, nil after.
  - **Debt funds:** more varied — some have tiered loads (e.g., 2% in the first 6 months, 1% from 6-12 months, nil after); others (short-duration, corporate bond) often have no exit load at all.
  - **Liquid and overnight funds:** typically **no exit load**.
  - **ELSS:** no exit load, but a **3-year hard lock-in** — redemption isn't possible before that regardless of load.
- Because SIP installments are separate lots, an investor who has SIP'd into an equity fund for 11 months and wants to fully exit will still pay exit load on most installments (only the earliest ones clear the 12-month mark) — factor this into any "exit this fund" recommendation, don't assume the load applies (or doesn't) to the whole position uniformly.

## Expense ratio (TER)

- SEBI approved a major TER restructuring (SEBI Mutual Funds Regulations, 2026), effective **1 April 2026**, that unbundles the TER into: Base Expense Ratio (BER), statutory levies (GST/STT/CTT/stamp duty/exchange charges — now moved outside the BER), and brokerage (capped separately at 5bps cash / 1bps derivatives).
- Caps were lowered across the board — roughly a 10bps cut on most AUM slabs, up to 15bps on some. Index funds' TER cap fell from 1.00% to 0.90%. Larger AUM slabs still carry lower caps than smaller ones (economies of scale passed to investors).
- Practical implication: expense ratios you might remember from before April 2026 are likely stale — always pull the fund's current `expense_ratio` live rather than assuming last year's number still holds, and don't assume Regular-plan vs Direct-plan gaps are the same size they used to be (they've generally narrowed as caps compressed).

## Sources (fetch fresh ones if re-verifying)
When re-verifying, prefer: AMFI India (amfiindia.com), SEBI circulars (sebi.gov.in), and reputable finance publications (ClearTax, Value Research, Cafemutual, Moneylife) — cross-check at least two sources since blog summaries sometimes lag actual regulatory text.
