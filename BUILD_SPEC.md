# Portfolio Risk Analytics Library — Build Spec

> **For Claude Code (and future me):** This is the spec for a project I'm building as quant-trading interview prep. The point of the project is that *I* write every line so I can defend each decision in interviews. Help me review, pressure-test, debug, and run tests — but do **not** write the implementation code for me. If I ask "how do I compute Sortino," ask me what I think first and Socratic-method me toward the answer. If I ask "why is my test failing," tell me what's failing and let me fix it.

**Goal:** A small, clean Python library that computes risk-adjusted performance metrics on daily equity return series, validates them against published statistics, and generates an automated summary report. Matches my resume bullets. Target: ~2 days.

**Rule for this build:** when I hit a design choice, I decide it myself and write one sentence in the README defending it. Those sentences become my interview answers.

---

## 1. Repository structure

```
portfolio-analytics/
├── README.md                 # what it does, how to run it, your design decisions
├── requirements.txt          # pandas, numpy, matplotlib, yfinance, pytest
├── portfolio_analytics/
│   ├── __init__.py
│   ├── data.py               # download prices, compute returns
│   ├── metrics.py            # the core: sharpe, sortino, mdd, vol
│   └── report.py             # summary table + plots
├── tests/
│   └── test_metrics.py       # hand-checked + synthetic-series tests
└── run_report.py             # entry point: tickers in, report out
```

Why a package and not one script: you'll reuse `metrics.py` in the backtest project next month, and "I structured it as an importable library" is a better interview sentence than "I have a script."

---

## 2. data.py

| Function | Signature | Notes |
|---|---|---|
| `load_prices` | `(tickers, start, end) -> pd.DataFrame` | yfinance; columns = tickers |
| `to_returns` | `(prices, method="simple") -> pd.DataFrame` | support "simple" and "log" |

**Decisions to make and defend (D1–D3):**
- **D1.** Adjusted close or raw close? What do splits and dividends do to your return series if you pick wrong?
- **D2.** Simple or log returns as the default? Which aggregates across time by summing, which across assets in a portfolio? Why do practitioners report simple?
- **D3.** What do you do with missing days / NaNs (holidays, IPO dates, misaligned tickers)? Drop, forward-fill, or align? What does each choice do to vol?

---

## 3. metrics.py — the core

All functions take a `pd.Series` of daily returns. Get these right and everything else is plumbing.

| Function | Signature |
|---|---|
| `annualized_return` | `(returns, periods_per_year=252) -> float` |
| `annualized_vol` | `(returns, periods_per_year=252) -> float` |
| `sharpe_ratio` | `(returns, rf_annual=0.0, periods_per_year=252) -> float` |
| `sortino_ratio` | `(returns, rf_annual=0.0, periods_per_year=252) -> float` |
| `max_drawdown` | `(returns) -> dict` (depth, peak date, trough date, recovery date or None) |
| `rolling_volatility` | `(returns, window=21, periods_per_year=252) -> pd.Series` |

**Decisions to make and defend (D4–D9) — this is the interview gold:**
- **D4.** Sample std (ddof=1) or population (ddof=0)? Know the trap: pandas `.std()` defaults to ddof=1, NumPy `.std()` to ddof=0. Pick one deliberately, say why.
- **D5.** Why multiply mean daily return by 252 but daily vol by **√252**? What assumption about returns (independence) does the √ rely on, and when is it violated in real markets?
- **D6.** Risk-free rate: convert annual rf to daily and subtract *before* computing the ratio, or bolt it on after? Do it properly — daily excess returns first. How do you de-annualize rf (divide by 252, or `(1+rf)^(1/252)-1`)? Does it matter at today's rates?
- **D7.** Sortino's denominator (downside deviation): std of only-the-negative returns, or root-mean-square of `min(r − target, 0)` over **all** observations, dividing by total N? Look up the standard definition. Note: the Allen Wang lab solution in your files does the first — the standard is the second. Implement the standard, and be ready to explain why the lab shortcut overstates the ratio when there are few down days.
- **D8.** Max drawdown: build the wealth path with `(1+r).cumprod()`, track the running max, drawdown = wealth/peak − 1, MDD = the minimum. The lab solution uses `cumsum()` — an additive approximation. Know why compounding is right and when the two diverge (big or volatile returns).
- **D9.** Why does Sortino exist at all — what does Sharpe punish that maybe it shouldn't? And one limitation of *both* (hint: what do they assume about the return distribution, and what do options-like strategies do to that assumption?).

---

## 4. report.py

- `summary_table(returns_df, rf_annual=0.0) -> pd.DataFrame` — one row per ticker: ann. return, ann. vol, Sharpe, Sortino, MDD, best/worst day.
- `plot_dashboard(returns_df)` — three panels: cumulative wealth, drawdown curve, rolling 21-day vol. Save to PNG.
- `run_report.py` ties it together: `python run_report.py SPY QQQ AAPL --start 2015-01-01` prints the table and saves the figure. (argparse, ~20 lines.)

---

## 5. tests/test_metrics.py — the "validated outputs" bullet

Three layers, in order of interview value:

1. **Hand-checked tiny arrays.** E.g., returns `[0.10, -0.05]`: compute wealth path, MDD, mean, std by hand on paper; assert your functions match. If you can't do this layer on paper, you can't defend the project.
2. **Synthetic series with known answers.** Constant positive returns → vol 0, MDD 0, Sharpe → ∞ (handle the divide-by-zero!). A series that only falls → MDD equals total loss. A single −50% day → MDD exactly −50%.
3. **Reality check vs published stats.** Run SPY 2015–2024; compare your annualized return/vol to published index figures (within tolerance — know why they won't match exactly: price vs total return, trading-day counts, your D1–D3 choices).

Run with `pytest`. A green test suite in the repo is worth more to a reviewer than any amount of code.

---

## 6. Milestones

- **Day 1 AM:** repo + venv + `data.py` working (you can print a returns DataFrame for SPY).
- **Day 1 PM:** all of `metrics.py`, deciding D4–D9 as you go, README notes after each.
- **Day 2 AM:** tests — all three layers green.
- **Day 2 PM:** report + plots + README polish + push to github.com/1achalk. Add the repo link under the resume's project entry.

**Stretch (only if ahead, don't gold-plate):** historical VaR/CVaR, beta vs SPY, Calmar ratio. Each is ~10 lines once the core exists.

---

## 7. The 10 questions you should be able to answer when done

1. Walk me through how you compute max drawdown.
2. Why √252? What breaks if returns are autocorrelated?
3. Sample vs population standard deviation — which did you use and why?
4. How exactly did you handle the risk-free rate?
5. What's the difference between Sharpe and Sortino, and when would they disagree the most?
6. Your Sortino — what's in the denominator, precisely?
7. Log vs simple returns — which did you use, and why?
8. How did you validate the library?
9. What's a weakness of Sharpe as a metric? (Distribution assumptions, manipulation by smoothing…)
10. If I gave you a *stream* of returns instead of a DataFrame, how would you compute running vol in O(1) memory? (← this is the bridge to the running-window lab questions in your files)

When you can answer all 10 without notes, the resume bullet is bulletproof.
