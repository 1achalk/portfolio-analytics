import numpy as np
import pandas as pd
import pytest

from portfolio_analytics import metrics
from portfolio_analytics import data

# --- Layer 1: hand-checked tiny arrays ---

def test_annualized_return_hand_checked():
    returns1 = pd.Series([0] * 252)
    returns2 = pd.Series([.01] * 252)

    results1 = metrics.annualized_return(returns1)
    results2 = metrics.annualized_return(returns2)

    assert results1 == pytest.approx(0.0)
    assert results2 == pytest.approx((1.01)**252 - 1)


def test_annualized_vol_hand_checked():
    returns = pd.Series([.01, -.01])
    ann_vol = metrics.annualized_vol(returns)
    assert ann_vol == pytest.approx(.01 * np.sqrt(504))


def test_max_drawdown_hand_checked():
    dates = pd.date_range('2020-01-01', periods = 3)
    returns = pd.Series([.1, -.2, .3], index = dates)

    results = metrics.max_drawdown(returns)

    assert results['depth'] == pytest.approx(-.2)
    assert results['trough_date'] == pd.Timestamp('2020-01-02')
    assert results['peak_date'] == pd.Timestamp('2020-01-01')
    assert results["recovery_date"] == pd.Timestamp('2020-01-03')


# --- Layer 2: synthetic series with known answers ---

def test_constant_positive_returns():
    # vol -> 0, MDD -> 0, Sharpe -> inf (handle divide-by-zero)
    returns = pd.Series([.01] * 252)

    assert metrics.annualized_vol(returns) == pytest.approx(0.0)
    assert metrics.max_drawdown(returns)['depth'] == pytest.approx(0.0)
    assert np.isnan(metrics.sharpe_ratio(returns))


def test_monotonic_decline_mdd_equals_total_loss():
    returns = pd.Series([-.01] * 252)
    dd = metrics.max_drawdown(returns)
    assert dd['depth'] == pytest.approx((.99**252 - .99) / .99)
    assert dd['recovery_date'] is None
    assert dd['trough_date'] == 251


def test_single_50pct_drawdown_day():
    returns = pd.Series([0, -.5])
    dd = metrics.max_drawdown(returns)

    assert dd['depth'] == pytest.approx(-.5)
    assert dd['trough_date'] == 1
    assert dd['peak_date'] == 0
    assert dd['recovery_date'] is None


# --- Layer 3: reality check vs published stats ---

def test_spy_2015_2024_annualized_stats_vs_published():
    
    #data downlaod
    prices = data.load_prices(['SPY'], '2015-01-01', '2024-12-31')
    returns = data.to_returns(prices)['SPY']

    #compute
    ann_ret = metrics.annualized_return(returns)
    ann_vol = metrics.annualized_vol(returns)
    sharpe = metrics.sharpe_ratio(returns)
    mdd = metrics.max_drawdown(returns)

    #asserts
    assert .08 < ann_ret < .18
    assert .14 < ann_vol < .22
    assert .4 < sharpe < 1
    assert -.4 < mdd['depth'] < -.25