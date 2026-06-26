# entry point: tickers in, report out
# usage: python run_report.py SPY QQQ AAPL --start 2015-01-01

import argparse
import matplotlib.pyplot as plt

from portfolio_analytics import data, metrics, reports


def main():
    parser = argparse.ArgumentParser(description="Portfolio risk analytics report")
    parser.add_argument("tickers", nargs="+")
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", default=None)
    args = parser.parse_args()

    prices = data.load_prices(args.tickers, args.start, args.end)
    returns = data.to_returns(prices)
    table = reports.summary_table(returns)
    print(table)

    reports.plot_dashboard(returns)
    plt.show()
    


if __name__ == "__main__":
    main()
