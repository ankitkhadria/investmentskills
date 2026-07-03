# investmentskills

A collection of [Claude Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for personal finance and investing — mutual funds, stocks, retirement planning, tax, and related workflows. Each skill is a self-contained folder that Claude (via Claude Code, Claude.ai, or Cowork) can load to gain a specific, structured capability, backed by live data rather than static advice.

## Available skills

| Skill | What it does | Use it for |
|---|---|---|
| [`mf-portfolio-rebalancer`](./mf-portfolio-rebalancer) | Reviews and rebalances an Indian mutual fund SIP portfolio (Mid-risk or Growth profile), using live fund data to evaluate holdings, benchmark against category/index/FD rates, and produce a modified holdings sheet with buy/hold/switch/exit actions. Keeps a running learnings log across uses. | "Review my mutual funds," "rebalance my portfolio," "should I switch this fund," "how do I beat FD returns," "design a portfolio for 15% CAGR." |

More skills will be added here over time (see [Adding a new skill](#adding-a-new-skill) below) — equities, tax planning, retirement/goal-based investing, insurance review, etc. are natural next additions.

## How to use a skill

**Claude Code**: copy the skill's folder into your project's `.claude/skills/` directory (or a global skills directory), and Claude will pick it up automatically when its description matches your request.

**Claude.ai / Cowork**: package the skill folder into a `.skill` file (a zip archive containing `SKILL.md` and its supporting files) and upload it via Settings → Capabilities → Skills. If you're working with Claude in this repo's context, you can also just point Claude at the folder and ask it to use it.

**Anthropic Skill spec**: each skill follows the standard anatomy —

```
skill-name/
├── SKILL.md          (required: YAML frontmatter + instructions)
├── references/       (optional: detail Claude loads into context as needed)
├── scripts/           (optional: deterministic helper code Claude can run)
└── assets/            (optional: templates/files used in output)
```

See Anthropic's [Agent Skills documentation](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for the full spec.

## Design principles for this collection

Skills in this repo are held to a few standards, because financial advice tooling has a higher bar than most:

1. **Live data over training knowledge.** A skill must fetch current data (fund NAVs, rates, tax rules, index levels) rather than rely on what a model was trained on — financial figures go stale fast, and confidently wrong numbers are worse than admitting uncertainty.
2. **Show the real numbers, not just a verdict.** Recommendations should come with the underlying data (returns vs. benchmark, cost of a proposed switch, backtested results with real historical data where feasible) so the user can verify the reasoning, not just trust it.
3. **Honest about uncertainty.** No skill in this repo should imply a guaranteed return or that any strategy "beats any market condition." Long-run targets are stated as targets with historical evidence behind them, with the volatility/downside that comes with them stated just as plainly as the upside.
4. **Cost-aware.** Any recommendation to buy/sell/switch should account for taxes, exit loads, and expense ratios explicitly — a recommendation that ignores transaction cost is incomplete.
5. **Accumulates judgment over time.** Where practical, a skill should keep a learnings log (see `mf-portfolio-rebalancer/references/learnings_log.md` for the pattern) so real outcomes from past runs inform future ones instead of every run starting from a blank slate.

## Adding a new skill

1. Create a new top-level folder named after the skill in kebab-case (e.g. `stock-portfolio-tracker`, `retirement-goal-planner`).
2. Follow the anatomy above. At minimum you need a `SKILL.md` with YAML frontmatter (`name`, `description`) and body instructions. Write the `description` to be a little "pushy" about when to trigger — include concrete trigger phrases a user would actually type, not just an abstract capability statement.
3. Apply the design principles above: live data sourcing, real numbers in outputs, honest uncertainty framing, cost-awareness where money movement is involved, and a learnings log if the skill will be used repeatedly over time on the same underlying thing (a portfolio, a goal, a plan).
4. Add a row to the [Available skills](#available-skills) table in this README: name (linked to the folder), a one-line description, and a few example trigger phrases.
5. If the skill produces backtests or numeric claims, verify them the way `mf-portfolio-rebalancer` does — real historical data, shown methodology, not asserted numbers.
6. Open a PR (or just commit directly if this stays a personal repo) with the new folder and README update in the same change.

## License

No license has been set for this repository yet — add one (MIT is a common default for this kind of tooling) if you intend for others to reuse these skills.
