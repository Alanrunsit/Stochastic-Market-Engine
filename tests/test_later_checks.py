"""Tests for the stress, robustness and forward scripts, using made-up prices."""

import numpy as np
import pandas as pd
import pytest

from experiments import forward, robustness, stress
from experiments.run import TICKERS


def make_prices(start="2026-09-01", end="2026-12-23", seed=4):
    dates = pd.bdate_range(start, end)
    rng = np.random.default_rng(seed)
    columns = {t: 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, len(dates))) for t in TICKERS}
    columns["BIL"] = 100 * np.cumprod(np.full(len(dates), 1.0001))
    return pd.DataFrame(columns, index=dates)


def test_cash_is_built_from_the_previous_days_yield(monkeypatch):
    dates = pd.bdate_range("2005-01-03", periods=3)
    close = pd.DataFrame({t: [100.0, 101.0, 102.0] for t in TICKERS}, index=dates)
    close[stress.YIELD] = [2.52, 5.04, 7.56]
    monkeypatch.setattr(stress.yf, "download", lambda *a, **k: {"Close": close})

    cash = stress.load_with_yield("2005-01-01", "2005-02-01")["BIL"]

    np.testing.assert_allclose(cash.pct_change().iloc[1:], [0.0001, 0.0002])


def test_matched_share_of_the_full_drop_is_everything():
    hold = pd.Series([0.1, -0.2, 0.05])
    cash = pd.Series(0.0, index=hold.index)
    assert stress.matched_share(hold, cash, -0.2)[0] == 1.0
    assert stress.matched_share(hold, cash, -0.1)[0] == 0.5


def test_weights_and_cash_add_up_to_the_whole_portfolio():
    weights = forward.target_weights(make_prices())
    assert set(weights) == set(TICKERS)
    assert all(0 <= w <= 1 / len(TICKERS) + 1e-12 for w in weights.values())


def test_forward_report_waits_for_enough_data():
    text = forward.report(make_prices())
    assert "0 forward days so far" in text
    assert "sharpe" not in text


def test_forward_report_scores_once_there_is_data():
    text = forward.report(make_prices(end="2027-03-31"))
    assert "Too short to judge" in text
    assert "vol_target_mix" in text


def test_robustness_grid_covers_every_setting():
    prices = make_prices("2010-01-04", "2011-12-30")
    results = robustness.grid(prices)
    assert len(results) == 18
    assert not results.isna().any().any()
