#!/usr/bin/env python3
"""
Classify SIP installments into short-term / long-term tax lots as of a given
evaluation (redemption) date. Each SIP installment is a separate purchase for
Indian capital-gains tax purposes (FIFO), so a SIP that has been running for
N months has a mix of long-term and short-term units once N > 12.

This script only buckets by holding period and lot fraction — it does NOT
apply tax rates (those live in references/tax_and_cost_rules.md and change
with policy, so keep them out of code). Combine this script's output with the
current rates from that file to estimate rupee tax impact.

Usage:
    python sip_tax_lots.py --start 2024-03-05 --frequency monthly \
        --eval-date 2026-07-03 --fund-type equity

    python sip_tax_lots.py --start 2024-03-05 --frequency monthly \
        --eval-date 2026-07-03 --fund-type debt --amount 5000

Arguments:
    --start        First SIP installment date (YYYY-MM-DD)
    --frequency    monthly | quarterly (default: monthly)
    --eval-date    Date of hypothetical redemption (YYYY-MM-DD, default: today)
    --fund-type    equity | debt-pre-apr2023 | debt-post-apr2023
                   (debt-post-apr2023: no LT/ST distinction, all slab-rate —
                    the script still reports holding period for exit-load
                    purposes even though tax treatment doesn't depend on it)
    --amount       ₹ amount per installment, equal across installments
                    (default: 1, i.e. output is expressed as a fraction of
                    total invested — multiply externally if you used 1)
    --lt-threshold-months  Long-term threshold in months (default: 12;
                    override only if a future rule change requires it)

Output: JSON to stdout with per-lot detail and aggregate long-term/short-term
totals (in the same units as --amount).
"""
import argparse
import json
from datetime import date, timedelta


def add_months(d: date, months: int) -> date:
    month = d.month - 1 + months
    year = d.year + month // 12
    month = month % 12 + 1
    day = min(d.day, [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
                       31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1])
    return date(year, month, day)


def parse_date(s: str) -> date:
    return date.fromisoformat(s)


def build_lots(start: date, frequency: str, eval_date: date):
    step = 1 if frequency == "monthly" else 3
    lots = []
    current = start
    i = 0
    while current <= eval_date:
        holding_days = (eval_date - current).days
        holding_months = holding_days / 30.4375
        lots.append({
            "installment_no": i + 1,
            "purchase_date": current.isoformat(),
            "holding_days": holding_days,
            "holding_months_approx": round(holding_months, 1),
        })
        i += 1
        current = add_months(start, i * step)
    return lots


def classify(lots, fund_type: str, amount_per_installment: float, lt_threshold_months: int):
    for lot in lots:
        is_long_term = lot["holding_months_approx"] >= lt_threshold_months
        lot["amount"] = amount_per_installment
        lot["holding_period_bucket"] = "long_term" if is_long_term else "short_term"
        if fund_type == "debt-post-apr2023":
            lot["tax_treatment"] = "slab_rate_regardless_of_holding_period"
        elif fund_type == "debt-pre-apr2023":
            lot["tax_treatment"] = "ltcg_with_indexation" if is_long_term else "slab_rate_stcg"
        elif fund_type == "equity":
            lot["tax_treatment"] = "ltcg_12.5pct_above_1.25L_annual_exemption" if is_long_term else "stcg_20pct"
        else:
            lot["tax_treatment"] = "unknown_fund_type"
    return lots


def summarize(lots):
    long_term_amt = sum(l["amount"] for l in lots if l["holding_period_bucket"] == "long_term")
    short_term_amt = sum(l["amount"] for l in lots if l["holding_period_bucket"] == "short_term")
    return {
        "total_lots": len(lots),
        "long_term_lots": sum(1 for l in lots if l["holding_period_bucket"] == "long_term"),
        "short_term_lots": sum(1 for l in lots if l["holding_period_bucket"] == "short_term"),
        "long_term_invested_amount": round(long_term_amt, 2),
        "short_term_invested_amount": round(short_term_amt, 2),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--start", required=True, help="First SIP installment date, YYYY-MM-DD")
    p.add_argument("--frequency", choices=["monthly", "quarterly"], default="monthly")
    p.add_argument("--eval-date", default=None, help="Redemption/evaluation date, YYYY-MM-DD (default: today)")
    p.add_argument("--fund-type", required=True, choices=["equity", "debt-pre-apr2023", "debt-post-apr2023"])
    p.add_argument("--amount", type=float, default=1.0, help="₹ per installment (default 1, i.e. fractional output)")
    p.add_argument("--lt-threshold-months", type=int, default=12)
    args = p.parse_args()

    start = parse_date(args.start)
    eval_date = parse_date(args.eval_date) if args.eval_date else date.today()

    lots = build_lots(start, args.frequency, eval_date)
    lots = classify(lots, args.fund_type, args.amount, args.lt_threshold_months)
    summary = summarize(lots)

    print(json.dumps({"fund_type": args.fund_type, "eval_date": eval_date.isoformat(),
                       "summary": summary, "lots": lots}, indent=2))


if __name__ == "__main__":
    main()
