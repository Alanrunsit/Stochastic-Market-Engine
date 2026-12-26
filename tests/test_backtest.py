"""Hand-checked tests for the backtest engine, strategy and evaluate()."""

import numpy as np
import pandas as pd
import pytest

from backtest import backtest, crossover_signal, evaluate

PRICES = np.array([100.0, 110.0, 121.0, 133.1, 146.41, 161.051])
# every day is +10%, so every daily return is exactly 0.10


def single_day_signal(day):
    """Strategy factory: signal is 1 on one day only, 0 everywhere else."""

    def strategy(prices):
        signal = np.zeros(len(prices))
        signal[day] = 1
        return signal

    return strategy


def test_signal_is_traded_the_next_period_not_the_same_one():
    # Prices: day 2 -> day 3 is a big jump, every other move is flat.
    prices = np.array([100.0, 100.0, 100.0, 150.0, 150.0, 150.0])
    # Signal fires on day 2's close. It can earn the day 2 -> day 3 jump
    # (return index 2), never the earlier flat days.
    net = backtest(prices, single_day_signal(2), cost_rate=0.0)
    assert net.iloc[2] == pytest.approx(0.5)
    assert net.drop(2).abs().sum() == pytest.approx(0.0)


def test_signal_on_the_jump_day_does_not_earn_the_jump():
    prices = np.array([100.0, 100.0, 150.0, 150.0, 150.0, 150.0])
    # Signal on day 2's close, after the 100 -> 150 jump (return index 1).
    # A strategy that peeked would earn 0.5. The engine must not.
    net = backtest(prices, single_day_signal(2), cost_rate=0.0)
    assert net.abs().sum() == pytest.approx(0.0)


def test_always_in_the_market_matches_buy_and_hold():
    always_in = lambda prices: np.ones(len(prices))
    net = backtest(PRICES, always_in, cost_rate=0.001)
    assert net.to_numpy() == pytest.approx(np.full(len(PRICES) - 1, 0.10))


def test_costs_are_charged_once_per_position_change():
    # Signal 0,0,1,1,0,0 -> position changes twice (enter, exit).
    def in_for_two_days(prices):
        return np.array([0, 0, 1, 1, 0, 0])

    free = backtest(PRICES, in_for_two_days, cost_rate=0.0)
    paid = backtest(PRICES, in_for_two_days, cost_rate=0.01)
    assert (free - paid).sum() == pytest.approx(2 * 0.01)


def test_strategy_settings_are_forwarded_to_the_strategy():
    seen = {}

    def spy_strategy(prices, fast, slow):
        seen.update(fast=fast, slow=slow)
        return np.zeros(len(prices))

    backtest(PRICES, spy_strategy, cost_rate=0.0, fast=3, slow=7)
    assert seen == {"fast": 3, "slow": 7}


def test_crossover_signal_is_zero_during_warm_up_then_one_in_an_uptrend():
    prices = np.arange(1.0, 11.0)  # steadily rising
    signal = crossover_signal(prices, short_window=2, long_window=4)
    assert signal.iloc[:3].tolist() == [0, 0, 0]  # no 4-day average yet
    assert signal.iloc[3:].tolist() == [1] * 7


@pytest.mark.parametrize(
    ("short_window", "long_window"),
    [(0, 10), (10, 0), (10, 10), (20, 10)],
)
def test_crossover_signal_rejects_invalid_windows(short_window, long_window):
    with pytest.raises(ValueError, match="short_window must be less than long_window"):
        crossover_signal([100, 101, 102], short_window, long_window)


def test_evaluate_compounds_returns_and_reports_total_return():
    metrics = evaluate([0.10, 0.10])
    assert metrics["total_return"] == pytest.approx(0.21)
    assert set(metrics) == {"total_return", "sharpe", "max_drawdown"}

def test_drawdown_counts_the_starting_dollar():
    metrics = evaluate([-.10, 0.05])
    assert metrics["max_drawdown"] == pytest.approx(-0.10)