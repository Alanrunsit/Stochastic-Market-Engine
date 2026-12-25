"""Run every candidate on every market over the development period.

    python -m experiments.run

This script never downloads prices after the development period, so the
holdout stays unseen.
"""

from pathlib import Path

import pandas as pd

from backtest import backtest, crossover_signal, evaluate
from data import fetch_close_prices
from experiments import strategies
from metrics import simple_returns

TICKERS = ["SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "GLD"]
WARMUP_START = "2009-01-01"
DEV_START = "2011-01-01"
DEV_END = "2021-06-30"  # exclusive
COST_RATE = 0.001
RESULTS = Path(__file__).parent / "results"

CANDIDATES = {
    "crossover": (crossover_signal, {"short_window": 50, "long_window": 200}),
    "price_above_ma": (strategies.price_above_ma, {}),
    "momentum": (strategies.momentum, {}),
    "crossover_band": (strategies.crossover_band, {}),
    "vol_target": (strategies.vol_target, {}),
    "trend_vol": (strategies.trend_vol, {}),
}


def score(prices, days, strategy, params):
    """Compare one strategy with buy-and-hold over the last `days` returns."""
    hold = pd.Series(simple_returns(prices))[-days:].reset_index(drop=True)
    net = backtest(prices, strategy, COST_RATE, **params)[-days:].reset_index(drop=True)
    position = pd.Series(strategy(prices, **params)).shift(1).fillna(0)
    turnover = position.iloc[-days:].diff().abs().sum()

    result, benchmark = evaluate(net), evaluate(hold)
    half = days // 2
    return {
        "sharpe": result["sharpe"],
        "hold_sharpe": benchmark["sharpe"],
        "sharpe_diff": result["sharpe"] - benchmark["sharpe"],
        "diff_first_half": evaluate(net[:half])["sharpe"] - evaluate(hold[:half])["sharpe"],
        "diff_second_half": evaluate(net[half:])["sharpe"] - evaluate(hold[half:])["sharpe"],
        "total_return": result["total_return"],
        "hold_total_return": benchmark["total_return"],
        "max_drawdown": result["max_drawdown"],
        "hold_max_drawdown": benchmark["max_drawdown"],
        "turnover": turnover,
    }


def summarize(results):
    """One row per candidate, with the pass/fail decision."""
    results = results.assign(
        beats=results["sharpe_diff"] > 0,
        drawdown_change=results["max_drawdown"] - results["hold_max_drawdown"],
    )
    summary = results.groupby("candidate", sort=False).agg(
        markets_beaten=("beats", "sum"),
        median_sharpe_diff=("sharpe_diff", "median"),
        median_first_half=("diff_first_half", "median"),
        median_second_half=("diff_second_half", "median"),
        median_drawdown_change=("drawdown_change", "median"),
        median_turnover=("turnover", "median"),
    )
    summary["passes"] = (summary["markets_beaten"] >= 5) & (
        summary["median_sharpe_diff"] > 0
    )
    return summary


def main():
    rows = []
    for ticker in TICKERS:
        prices = fetch_close_prices(ticker, start=WARMUP_START, end=DEV_END)
        days = len(fetch_close_prices(ticker, start=DEV_START, end=DEV_END)) - 1
        for name, (strategy, params) in CANDIDATES.items():
            row = score(prices, days, strategy, params)
            rows.append({"candidate": name, "ticker": ticker, "days": days, **row})

    results = pd.DataFrame(rows)
    summary = summarize(results)
    RESULTS.mkdir(exist_ok=True)
    results.to_csv(RESULTS / "round1.csv", index=False, float_format="%.4f")
    summary.to_csv(RESULTS / "round1_summary.csv", float_format="%.4f")

    print(results.pivot(index="ticker", columns="candidate", values="sharpe_diff").round(2))
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
