# summary table + plots

import matplotlib.pyplot as plt
import pandas as pd

from portfolio_analytics import metrics


def summary_table(returns_df, rf_annual=0.0):
    """
    One row per ticker: ann. return, ann. vol, Sharpe, Sortino, MDD,
    best/worst day.
    """

    rows = []
    
    for tick in returns_df.columns:
        ann_return = metrics.annualized_return(returns_df[tick])
        ann_vol = metrics.annualized_vol(returns_df[tick])
        sharpe = metrics.sharpe_ratio(returns_df[tick])
        sortino = metrics.sortino_ratio(returns_df[tick])
        mdd = metrics.max_drawdown(returns_df[tick])
        best_day = returns_df[tick].max()
        worst_day = returns_df[tick].min()
        rows.append({'ticker': tick,'ann_return': ann_return, 
                     'ann_vol': ann_vol, 'sharpe': sharpe, 'sortino': sortino,
                     'mdd_depth': mdd['depth'], 'best_day': best_day, 'worst_day': worst_day})

    return pd.DataFrame(rows).set_index('ticker')



def plot_dashboard(returns_df):
    """
    Three panels: cumulative wealth, drawdown curve, rolling 21-day vol.
    Saves figure to PNG.
    """
    
    fig, axes = plt.subplots(3,1,figsize=(12,10))

    wealth = (1+returns_df).cumprod()
    drawdown = wealth / wealth.cummax() -1



    axes[0].plot(wealth)
    axes[0].set_title('Cumulative Wealth')
    axes[0].set_ylabel('Wealth ($)')
    axes[0].legend()

    axes[1].plot(drawdown)
    axes[1].fill_between(drawdown.index, drawdown.min(axis=1), 0, alpha=.3)
    axes[1].set_title('Drawdown')
    axes[1].set_ylabel('Drawdown')
    
    for tick in returns_df.columns:
        vol = metrics.rolling_volatility(returns_df[tick])
        axes[2].plot(vol, label=tick)

    axes[2].set_title('Stocks')
    axes[2].set_ylabel('Annualized Volatility')
    axes[2].legend()

    plt.tight_layout()
    fig.savefig('dashboard.png')
    plt.show()

    


