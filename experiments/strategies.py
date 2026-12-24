"""Candidate strategies for the experiments.

Each function takes prices and returns a position between 0 (cash) and
1 (fully invested) for every day, using only prices up to that day. The
one-day delay and trading costs are applied by backtest.backtest.
"""

import numpy as np
import pandas as pd

from metrics import TRADING_DAYS


def price_above_ma(prices, window=200):
    """Invested when the price is above its moving average."""
    prices = pd.Series(prices, dtype=float)
    return (prices > prices.rolling(window).mean()).astype(float)


def momentum(prices, lookback=252):
    """Invested when the price is above its level `lookback` days ago."""
    prices = pd.Series(prices, dtype=float)
    return (prices > prices.shift(lookback)).astype(float)


def crossover_band(prices, short_window=50, long_window=200, band=0.01):
    """Moving-average crossover that ignores gaps smaller than `band`."""
    prices = pd.Series(prices, dtype=float)
    short_ma = prices.rolling(short_window).mean()
    long_ma = prices.rolling(long_window).mean()
    position = pd.Series(np.nan, index=prices.index)
    position[short_ma > long_ma * (1 + band)] = 1.0
    position[short_ma < long_ma * (1 - band)] = 0.0
    # Inside the band, keep whatever was held before.
    return position.ffill().fillna(0.0)


def vol_target(prices, target=0.15, window=20):
    """Scale the position down when recent volatility is above `target`."""
    prices = pd.Series(prices, dtype=float)
    volatility = prices.pct_change().rolling(window).std() * np.sqrt(TRADING_DAYS)
    return (target / volatility).clip(upper=1.0).fillna(0.0)


def trend_vol(prices, trend_window=200, target=0.15, vol_window=20):
    """Volatility-scaled position, held only in an uptrend."""
    return price_above_ma(prices, trend_window) * vol_target(prices, target, vol_window)
