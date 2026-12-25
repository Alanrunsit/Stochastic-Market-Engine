"""Show how much the timing of a trade changes a backtest.

    python -m experiments.lookahead

Uses SPY, 2011 to 2025, the same dates as backtest.py.
"""

from pathlib import Path

import pandas as pd

from backtest import backtest, crossover_signal, evaluate
from data import fetch_close_prices
from experiments import strategies
from metrics import simple_returns

COST_RATE = 0.001
RESULTS = Path(__file__).parent / "results"


def peeks_at_tomorrow(prices):
    """A deliberately broken strategy: invested only if tomorrow closes higher."""
    prices = pd.Series(prices, dtype=float)
    return (prices.shift(-1) > prices).astype(float)


def shifted(strategy, days):
    """The same strategy acting later (positive days) or earlier (negative)."""

    def moved(prices, **params):
        return pd.Series(strategy(prices, **params)).shift(days).fillna(0)

    return moved


def rows(prices):
    crossover = (crossover_signal, {"short_window": 50, "long_window": 200})
    volatility = (strategies.vol_target, {})
    cases = []
    for label, (strategy, params) in [("50/200", crossover), ("vol target", volatility)]:
        cases += [
            (f"{label}: today's close earns today's move (wrong)", shifted(strategy, -1), params),
            (f"{label}: as built, trade at the signal's close", strategy, params),
            (f"{label}: trade one day later", shifted(strategy, 1), params),
        ]
    cases.append(("signal that reads tomorrow's price (wrong)", peeks_at_tomorrow, {}))

    table = [
        {"case": name, **evaluate(backtest(prices, strategy, COST_RATE, **params))}
        for name, strategy, params in cases
    ]
    table.append({"case": "buy and hold", **evaluate(simple_returns(prices))})
    return pd.DataFrame(table)


def main():
    prices = fetch_close_prices("SPY", start="2011-01-01", end="2026-01-01")
    table = rows(prices)
    RESULTS.mkdir(exist_ok=True)
    table.to_csv(RESULTS / "lookahead.csv", index=False, float_format="%.4f")
    print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
