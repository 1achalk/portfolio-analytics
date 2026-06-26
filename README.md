# Portfolio Analytics

A small Python library that computes risk-adjusted performance metrics on daily equity return series — Sharpe ratio, Sortino ratio, max drawdown, rolling volatility — validates them against published index statistics, and generates an automated summary report.

Every metric is backed by tests at three levels: hand-checked arithmetic, synthetic edge cases with known answers, and a sanity check against real SPY data.

## Features

- **Data pipeline** — pulls adjusted daily prices via `yfinance`, computes simple returns, aligns dates across tickers, and warns when overlap between tickers is too small to compare reliably.
- **Risk metrics** — annualized return (CAGR), annualized volatility, Sharpe ratio, Sortino ratio, max drawdown (with peak/trough/recovery dates), rolling volatility.
- **Reporting** — a one-row-per-ticker summary table and a 3-panel dashboard (cumulative wealth, drawdown curve, rolling 21-day volatility).
- **CLI entry point** — run a full report on any set of tickers with one command.

## Setup

```bash
git clone <repo-url>
cd portfolio-analytics
python -m venv venv
source venv/bin/activate          # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python run_report.py AAPL SPY --start 2020-01-01 --end 2024-12-31
```

This prints a summary table and opens a 3-panel dashboard plot.

```
        ann_return   ann_vol    sharpe   sortino  mdd_depth  best_day  worst_day
ticker
AAPL      0.283132  0.316891  0.945262  1.402279  -0.314273  0.119808  -0.128647
SPY       0.143730  0.210048  0.745032  1.041274  -0.337172  0.090603  -0.109424
```

Or use it as a library directly:

```python
from portfolio_analytics import data, metrics

prices  = data.load_prices(["AAPL", "SPY"], "2020-01-01", "2024-12-31")
returns = data.to_returns(prices)

metrics.sharpe_ratio(returns["AAPL"])
metrics.max_drawdown(returns["SPY"])
```

## Project structure

```
portfolio_analytics/
├── data.py       # download prices, compute returns
├── metrics.py    # annualized return/vol, Sharpe, Sortino, max drawdown, rolling vol
└── reports.py    # summary table + 3-panel dashboard plot
tests/
└── test_metrics.py   # hand-checked, synthetic, and real-data tests
run_report.py     # CLI entry point
```

## Design decisions

Each function in this library reflects a deliberate choice, not a default. The full reasoning for each is below — see [`BUILD_SPEC.md`](BUILD_SPEC.md) for the original spec these were written against.

**D1 — Raw or adjusted close?** Adjusted close ensures returns reflect stock splits and dividend payments, rather than showing an artificial price drop on ex-dividend dates.

**D2 — Simple or log returns?** Simple returns are what shows up in the real world and are easier to use for portfolio-level returns given asset weights (they're linear; log returns aren't). The large divergence between simple and log returns at bigger magnitudes (via Taylor expansion) supports simple returns as the default.

**D3 — Handling NaNs / misaligned dates?** Compute returns per ticker first, then drop dates without observations for all tickers (common-date intersection), and warn if the overlap is small relative to the date range requested — comparing tickers over a too-small overlapping window produces misleading relative statistics.

**D4 — Sample (ddof=1) or population (ddof=0) std?** Used ddof=1 since the daily return series is a *sample* used to estimate the volatility of an ongoing return-generating process, not the entire population — this also matches pandas' `.std()` default.

**D5 — Why mean × 252 but vol × √252?** Variance is additive under the independence assumption (Var of a sum = sum of variances), so std scales by √N. This breaks down under volatility clustering (e.g. 2008, 2020), where a calm-period vol estimate understates the risk of a regime change.

**D6 — Risk-free rate handling?** Computed daily excess returns (`return − daily_rf`) *before* taking the mean/std, then annualized. De-annualized rf using compounding, `(1+rf)^(1/252) - 1`, to stay consistent with how the wealth path compounds (D8).

**D7 — Sortino's downside deviation?** RMS of `min(r - target, 0)` across **all** N observations, not just the down days — using only the down days as the sample understates the deviation and overstates Sortino when down days are rare.

**D8 — Max drawdown: compounding or additive wealth path?** Built the wealth path via `(1+r).cumprod()` rather than `cumsum()` — cumsum doesn't track real dollar value (e.g. for `[0.10, -0.05]`, cumprod gives the true +4.5% vs cumsum's misleading +5.0%), and the gap widens with larger or more volatile returns.

**D9 — Limitations of Sharpe/Sortino?** Sharpe penalizes upside volatility the same as downside, which is unfair to e.g. a buy-and-hold position with a few huge up days. Both Sharpe and Sortino assume roughly symmetric returns, so a skewed strategy (short-vol/options) can show a great ratio while carrying hidden tail risk.

## Testing

```bash
pytest tests/ -v
```

Tests run at three levels of rigor:

1. **Hand-checked arrays** — tiny return series where the expected output is computed by hand (e.g. a constant-return series' exact CAGR).
2. **Synthetic series with known answers** — a constant-return series has zero volatility and a Sharpe ratio that's undefined (`NaN`, not a crash); a single −50% day produces exactly −50% max drawdown.
3. **Reality check** — SPY 2015–2024 annualized return, volatility, Sharpe, and max drawdown are checked against plausible published ranges.

## Stack

Python, pandas, NumPy, matplotlib, yfinance, pytest.

## License

MIT — see [LICENSE](LICENSE).
