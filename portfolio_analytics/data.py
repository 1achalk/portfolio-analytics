# loads prices and calculates returns

import pandas as pd
import yfinance as yf
import numpy as np 

def load_prices(tickers, start, end):
    """
    Returns a DataFrame of prices, columns = tickers.
    Design decisions: README D1 (adjusted vs raw close).
    """

    df = yf.download(tickers, start, end, auto_adjust = True) 
    #accounts for dividends and stock splits

    return df['Close']


def to_returns(prices, method="simple"):
    """
    Returns a DataFrame of returns, columns = tickers.
    Design decisions: README D2 (simple vs log), D3 (NaN handling,
    date alignment across tickers, overlap warning).
    """

    if method == "simple":
        returns = prices.pct_change()
    elif method == "log":
        returns = np.log(prices/prices.shift(1))
    else:
        raise ValueError(f"unknown method: {method}")
    
    requested = len(returns)
    returns = returns.dropna() # remove all dates without oberservations for both assets

    fulfilled = len(returns)

    if fulfilled/requested < .8:
        print(f"low dates coverage: {fulfilled/requested}")

    return returns