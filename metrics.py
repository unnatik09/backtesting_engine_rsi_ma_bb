import numpy as np
import pandas as pd


def calculate_cagr(equity, periods_per_year=252):
    if len(equity) < 2:
        return 0.0

    start = equity[0]
    end = equity[-1]

    if start <= 0:
        return 0.0

    years = len(equity) / periods_per_year
    return (end / start) ** (1 / years) - 1


def calculate_sharpe(equity, periods_per_year=252):
    # Use log returns for more stability
    series = pd.Series(equity)
    returns = np.log(series).diff().dropna()

    if returns.std() == 0:
        return 0.0

    return (returns.mean() / returns.std()) * np.sqrt(periods_per_year)


def calculate_max_drawdown(equity):
    series = pd.Series(equity)
    peak = series.cummax()
    drawdown = (series - peak) / peak
    return drawdown.min()


def rolling_sharpe(equity, window=252):
    equity_series = pd.Series(equity)
    returns = np.log(equity_series).diff().dropna()

    rolling_mean = returns.rolling(window).mean()
    rolling_std = returns.rolling(window).std()

    sharpe = (rolling_mean / rolling_std) * np.sqrt(252)
    return sharpe


def daily_pnl(equity):
    equity_series = pd.Series(equity)
    pnl = equity_series.diff().fillna(0)
    return pnl

