"""Tests for the experiment strategies and scoring."""

import numpy as np
import pandas as pd
import pytest

from experiments import strategies
from experiments.run import score, summarize

ALL = [
    strategies.price_above_ma,
    strategies.momentum,
    strategies.crossover_band,
    strategies.vol_target,
    strategies.trend_vol,
]


def random_prices(days=600, seed=0):
    steps = np.random.default_rng(seed).normal(0.0003, 0.012, days)
    return 100 * np.cumprod(1 + steps)


@pytest.mark.parametrize("strategy", ALL)
def test_positions_do_not_depend_on_future_prices(strategy):
    prices = random_prices()
    full = strategy(prices)
    for cut in (260, 400, 555):
        pd.testing.assert_series_equal(strategy(prices[:cut]), full.iloc[:cut])


@pytest.mark.parametrize("strategy", ALL)
def test_positions_stay_between_cash_and_fully_invested(strategy):
    position = strategy(random_prices())
    assert not position.isna().any()
    assert position.between(0, 1).all()
    assert position.iloc[0] == 0


def test_band_keeps_the_previous_position_for_small_gaps():
    prices = [100, 100, 110, 121, 121, 121.1]
    position = strategies.crossover_band(prices, short_window=1, long_window=2, band=0.01)
    assert position.tolist() == [0, 0, 1, 1, 1, 1]


def test_vol_target_holds_less_when_prices_swing_more():
    calm = 100 * np.cumprod(1 + np.tile([0.002, -0.001], 40))
    wild = 100 * np.cumprod(1 + np.tile([0.04, -0.035], 40))
    assert strategies.vol_target(calm).iloc[-1] == 1.0
    assert strategies.vol_target(wild).iloc[-1] < 0.5


def test_always_invested_strategy_matches_buy_and_hold():
    always_in = lambda prices: pd.Series(1.0, index=range(len(prices)))
    result = score(random_prices(), 300, always_in, {})
    assert result["sharpe_diff"] == pytest.approx(0)
    assert result["turnover"] == 0


def test_candidate_must_beat_five_markets_to_pass():
    def rows(name, wins):
        return [
            {
                "candidate": name,
                "sharpe_diff": 0.1 if i < wins else -0.1,
                "diff_first_half": 0.0,
                "diff_second_half": 0.0,
                "max_drawdown": -0.2,
                "hold_max_drawdown": -0.3,
                "turnover": 1.0,
            }
            for i in range(7)
        ]

    summary = summarize(pd.DataFrame(rows("five", 5) + rows("four", 4)))
    assert summary.loc["five", "passes"]
    assert not summary.loc["four", "passes"]
