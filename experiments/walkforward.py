"""Walk-forward test of the moving-average pairs. Rules are in README.md.

    python -m experiments.walkforward
"""

from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

from backtest import backtest, crossover_signal, evaluate
from metrics import sharpe_ratio, simple_returns

PAIRS = [(20, 50), (50, 200), (100, 300)]
TRAIN_DAYS = 1260  # about five years
COST_RATE = 0.001
TEST_YEARS = range(2011, 2026)
RESULTS = Path(__file__).parent / "results"


def pair_returns(prices, pair):
    """Net daily returns of one pair. Item i is the move from day i to day i+1."""
    short, long = pair
    return backtest(prices, crossover_signal, COST_RATE, short_window=short, long_window=long)


def choose_pairs(prices, years, test_years=TEST_YEARS, train_days=TRAIN_DAYS):
    """For each test year, the pair with the best Sharpe just before it began.

    years: the calendar year of each price. Only prices up to the last close of
    the year before are used for a year's choice.
    """
    years = np.asarray(years)
    returns = {pair: pair_returns(prices, pair) for pair in PAIRS}
    hold = pd.Series(simple_returns(prices))

    choices = []
    for year in test_years:
        inside = np.flatnonzero(years == year)
        start = inside[0] - 1  # last close before the year
        if start - train_days < 0:
            raise ValueError(f"Not enough history before {year}")
        train = slice(start - train_days, start)
        test = slice(start, inside[-1])

        train_scores = {p: sharpe_ratio(returns[p].iloc[train]) for p in PAIRS}
        test_scores = {p: sharpe_ratio(returns[p].iloc[test]) for p in PAIRS}
        chosen = max(PAIRS, key=train_scores.get)
        best = max(test_scores.values())

        choices.append({
            "year": year,
            "chosen": chosen,
            "start": start,
            "stop": inside[-1],
            "train_edge": train_scores[chosen] - sharpe_ratio(hold.iloc[train]),
            "test_edge": test_scores[chosen] - sharpe_ratio(hold.iloc[test]),
            "chosen_was_best": bool(np.isclose(test_scores[chosen], best)),
            "pairs_tied_for_best": int(sum(np.isclose(s, best) for s in test_scores.values())),
        })
    return pd.DataFrame(choices)


def stitched_signal(prices, choices):
    """One signal that switches to each year's chosen pair."""
    signal = np.zeros(len(prices))
    for row in choices.itertuples():
        short, long = row.chosen
        yearly = crossover_signal(prices, short, long).to_numpy()
        signal[row.start:row.stop] = yearly[row.start:row.stop]
    return signal


def compare(prices, choices):
    """Walk-forward, each fixed pair, and buy-and-hold over all the test days."""
    days = slice(choices["start"].iloc[0], choices["stop"].iloc[-1])
    signal = stitched_signal(prices, choices)
    series = {"walk-forward": backtest(prices, lambda _: signal, COST_RATE)}
    for short, long in PAIRS:
        series[f"always {short}/{long}"] = pair_returns(prices, (short, long))
    series["buy and hold"] = pd.Series(simple_returns(prices))

    return pd.DataFrame(
        {name: evaluate(returns.iloc[days]) for name, returns in series.items()}
    ).T


def main():
    close = yf.download(
        "SPY", start="2004-01-01", end="2026-01-01", progress=False, auto_adjust=True
    )["Close"]["SPY"].dropna()
    prices = close.to_numpy()

    choices = choose_pairs(prices, close.index.year)
    table = compare(prices, choices)

    RESULTS.mkdir(exist_ok=True)
    yearly = choices.drop(columns=["start", "stop"]).assign(
        chosen=choices["chosen"].map(lambda p: f"{p[0]}/{p[1]}")
    )
    yearly.to_csv(RESULTS / "walkforward_years.csv", index=False, float_format="%.4f")
    table.to_csv(RESULTS / "walkforward.csv", float_format="%.4f")

    print(yearly.round(2).to_string(index=False))
    print(table.round(4).to_string())
    print(f"Chosen pair was best (or tied) the next year: "
          f"{choices['chosen_was_best'].sum()} of {len(choices)}")
    print(f"Years with all three pairs tied: {(choices['pairs_tied_for_best'] == 3).sum()}")
    print(f"Average Sharpe edge over holding: {choices['train_edge'].mean():+.2f} in training, "
          f"{choices['test_edge'].mean():+.2f} the next year")


if __name__ == "__main__":
    main()
