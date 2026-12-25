"""Checks for the walk-forward test, on made-up prices."""

import numpy as np
import pytest

from experiments.walkforward import PAIRS, choose_pairs, compare, stitched_signal

YEAR = 250


def made_up(seed=3, years=8):
    rng = np.random.default_rng(seed)
    prices = 100 * np.cumprod(1 + rng.normal(0.0003, 0.012, YEAR * years))
    calendar = np.repeat(np.arange(2000, 2000 + years), YEAR)
    return prices, calendar


def choose(prices, calendar):
    return choose_pairs(prices, calendar, test_years=range(2005, 2008), train_days=900)


def test_one_choice_per_test_year_and_the_years_join_up():
    choices = choose(*made_up())

    assert choices["year"].tolist() == [2005, 2006, 2007]
    assert choices["start"].tolist()[1:] == choices["stop"].tolist()[:-1]
    assert set(choices["chosen"]) <= set(PAIRS)


def test_a_years_choice_ignores_that_year_and_everything_after_it():
    prices, calendar = made_up()
    changed = prices.copy()
    first_day_of_2006 = np.flatnonzero(calendar == 2006)[0]
    changed[first_day_of_2006:] *= np.random.default_rng(9).uniform(
        0.5, 1.5, len(prices) - first_day_of_2006
    )

    before, after = choose(prices, calendar), choose(changed, calendar)

    assert before["chosen"].tolist()[:2] == after["chosen"].tolist()[:2]
    assert before["train_edge"].iloc[1] == pytest.approx(after["train_edge"].iloc[1])
    np.testing.assert_array_equal(
        stitched_signal(prices, before)[:first_day_of_2006],
        stitched_signal(changed, after)[:first_day_of_2006],
    )


def test_compare_reports_walk_forward_fixed_pairs_and_holding():
    prices, calendar = made_up()

    table = compare(prices, choose(prices, calendar))

    assert list(table.index) == [
        "walk-forward", "always 20/50", "always 50/200", "always 100/300", "buy and hold"
    ]


def test_too_little_history_is_an_error():
    prices, calendar = made_up()

    with pytest.raises(ValueError, match="Not enough history"):
        choose_pairs(prices, calendar, test_years=[2001], train_days=900)
