"""Checks that try to prove the backtest wrong.

1. A second, deliberately plain version of the engine must agree with it.
2. No strategy's past signals may change when future prices change.
"""

import numpy as np
import pandas as pd
import pytest

from backtest import backtest, crossover_signal
from experiments import strategies
from experiments.lookahead import peeks_at_tomorrow
from metrics import max_drawdown

STRATEGIES = {
    "crossover": (crossover_signal, {"short_window": 20, "long_window": 50}),
    "price_above_ma": (strategies.price_above_ma, {"window": 50}),
    "momentum": (strategies.momentum, {"lookback": 60}),
    "crossover_band": (strategies.crossover_band, {"short_window": 20, "long_window": 50}),
    "vol_target": (strategies.vol_target, {}),
    "trend_vol": (strategies.trend_vol, {"trend_window": 50}),
}


def random_prices(seed, days=400):
    rng = np.random.default_rng(seed)
    return 100 * np.cumprod(1 + rng.normal(0.0003, 0.012, days))


def plain_backtest(prices, signal, cost_rate):
    """The engine written as a day-by-day loop, with no pandas."""
    net = []
    held_yesterday = None
    for day in range(1, len(prices)):
        held = signal[day - 1]  # decided at yesterday's close
        change = 0 if held_yesterday is None else abs(held - held_yesterday)
        net.append(held * (prices[day] / prices[day - 1] - 1) - change * cost_rate)
        held_yesterday = held
    return np.array(net)


@pytest.mark.parametrize("seed", range(20))
def test_engine_agrees_with_a_plain_loop(seed):
    prices = random_prices(seed)
    signal = np.random.default_rng(seed + 100).random(len(prices))

    net = backtest(prices, lambda _: signal, cost_rate=0.002)

    assert net.to_numpy() == pytest.approx(plain_backtest(prices, signal, 0.002))


@pytest.mark.parametrize("seed", range(5))
def test_max_drawdown_agrees_with_checking_every_pair_of_days(seed):
    path = random_prices(seed, days=200)
    worst = min(path[j] / path[i] - 1 for i in range(200) for j in range(i, 200))

    assert max_drawdown(path) == pytest.approx(worst)


def uses_the_future(strategy, prices, **params):
    """True if changing later prices changes any earlier signal."""
    original = np.asarray(strategy(prices, **params), dtype=float)
    noise = np.random.default_rng(1)
    for cut in range(100, len(prices) - 1, 25):
        changed = prices.copy()
        changed[cut + 1:] *= noise.uniform(0.5, 1.5, len(prices) - cut - 1)
        again = np.asarray(strategy(changed, **params), dtype=float)
        if not np.allclose(original[: cut + 1], again[: cut + 1]):
            return True
    return False


@pytest.mark.parametrize("name", STRATEGIES)
def test_no_strategy_uses_future_prices(name):
    strategy, params = STRATEGIES[name]

    assert not uses_the_future(strategy, random_prices(7), **params)


def test_the_check_catches_a_strategy_that_peeks():
    assert uses_the_future(peeks_at_tomorrow, random_prices(7))


def test_the_engine_alone_does_not_stop_a_peeking_strategy():
    # The one-day delay cannot help if the signal itself already knows tomorrow.
    prices = random_prices(7)

    net = backtest(prices, peeks_at_tomorrow, cost_rate=0.0)

    assert (net >= 0).all()  # never has a losing day
