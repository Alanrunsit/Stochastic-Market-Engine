"""Tests for the round 2 portfolio comparison."""

import numpy as np
import pandas as pd
import pytest

from experiments.round2 import bootstrap_range, compare, mix


def make_prices(days=300):
    rng = np.random.default_rng(1)
    dates = pd.bdate_range("2011-01-03", periods=days)
    columns = {
        name: 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, days)) for name in ("A", "B")
    }
    columns["BIL"] = 100 * np.cumprod(np.full(days, 1.0001))
    return pd.DataFrame(columns, index=dates)


def always_in(prices):
    return pd.Series(1.0, index=range(len(prices)))


def never_in(prices):
    return pd.Series(0.0, index=range(len(prices)))


def test_fully_invested_mix_matches_holding():
    excess, hold, _, invested = mix(make_prices(), always_in)
    np.testing.assert_allclose(excess, hold)
    assert invested.iloc[0] == 1


def test_all_cash_earns_exactly_cash():
    excess, _, cash, _ = mix(make_prices(), never_in)
    np.testing.assert_allclose(excess, 0)
    assert cash.iloc[0] == pytest.approx(0.0001)


def test_position_is_applied_the_following_day():
    def only_day_five(prices):
        position = pd.Series(0.0, index=range(len(prices)))
        position[5] = 1.0
        return position

    _, _, _, invested = mix(make_prices(), only_day_five, cost_rate=0)
    # Returns start at day 1, so day 6's return sits at position 5.
    assert np.flatnonzero(invested.to_numpy()).tolist() == [5]


def test_holding_itself_does_not_pass():
    excess, hold, cash, invested = mix(make_prices(), always_in)
    _, checks = compare(excess, hold, cash, invested)
    assert checks["sharpe_diff"] == pytest.approx(0)
    assert not checks["passes"]


def test_bootstrap_range_is_zero_for_identical_series():
    returns = np.random.default_rng(2).normal(0.0005, 0.01, 500)
    assert bootstrap_range(returns, returns, draws=50) == (0.0, 0.0)
