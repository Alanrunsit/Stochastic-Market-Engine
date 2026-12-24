"""Round 2: volatility targeting on an equal mix of seven markets.

    python -m experiments.round2

Downloads stop at the end of the development period.
"""

import numpy as np
import pandas as pd
import yfinance as yf

from backtest import backtest, evaluate
from experiments import strategies
from experiments.run import COST_RATE, DEV_END, DEV_START, RESULTS, TICKERS, WARMUP_START
from metrics import sharpe_ratio

CASH = "BIL"
MARGIN = 0.10


def load_prices(end=DEV_END):
    """Adjusted closes, one column per ticker, on shared trading days."""
    frame = yf.download(
        TICKERS + [CASH], start=WARMUP_START, end=end,
        progress=False, auto_adjust=True,
    )["Close"]
    missing = [t for t in TICKERS + [CASH] if t not in frame or frame[t].isna().all()]
    if missing:
        raise RuntimeError(f"No data for {missing}")
    return frame.dropna()


def mix(prices, strategy, cost_rate=COST_RATE):
    """Daily returns above cash for the strategy mix and the buy-and-hold mix.

    Also returns the cash return and the strategy's invested share each day.
    """
    cash = prices[CASH].pct_change().iloc[1:].to_numpy()
    excess, hold, invested = [], [], []
    for ticker in prices.columns.drop(CASH):
        series = prices[ticker].to_numpy()
        net = backtest(series, strategy, cost_rate).to_numpy()
        position = pd.Series(strategy(series)).shift(1).fillna(0).iloc[1:].to_numpy()
        # The invested part earns the market; the rest earns cash.
        excess.append(net - position * cash)
        hold.append(series[1:] / series[:-1] - 1 - cash)
        invested.append(position)

    index = prices.index[1:]
    return (
        pd.Series(np.mean(excess, axis=0), index=index),
        pd.Series(np.mean(hold, axis=0), index=index),
        pd.Series(cash, index=index),
        pd.Series(np.mean(invested, axis=0), index=index),
    )


def bootstrap_range(strategy, hold, block=21, draws=2000, seed=0):
    """5th to 95th percentile of the Sharpe difference.

    Resamples blocks of consecutive days, taking the same days for both series.
    """
    strategy, hold = np.asarray(strategy), np.asarray(hold)
    days = len(strategy)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, days, size=(draws, days // block + 1))
    picks = ((starts[:, :, None] + np.arange(block)) % days).reshape(draws, -1)[:, :days]
    differences = [sharpe_ratio(strategy[p]) - sharpe_ratio(hold[p]) for p in picks]
    return tuple(np.percentile(differences, [5, 95]))


def compare(excess, hold, cash, invested):
    """Score the candidate against the benchmark and the fixed-share control."""
    share = invested.mean()
    control = hold * share
    half = len(excess) // 2

    def difference(part):
        return sharpe_ratio(excess[part]) - sharpe_ratio(hold[part])

    rows = {}
    for name, series in [("vol_target_mix", excess), ("hold_mix", hold), ("control", control)]:
        # Add cash back for money values: total return and worst drop.
        money = evaluate(series + cash)
        rows[name] = {
            "sharpe": sharpe_ratio(series),
            "total_return": money["total_return"],
            "max_drawdown": money["max_drawdown"],
        }
    table = pd.DataFrame(rows).T

    low, high = bootstrap_range(excess, hold)
    checks = {
        "average_invested": share,
        "sharpe_diff": difference(slice(None)),
        "diff_first_half": difference(slice(None, half)),
        "diff_second_half": difference(slice(half, None)),
        "range_low": low,
        "range_high": high,
    }
    checks["passes"] = bool(
        checks["sharpe_diff"] >= MARGIN
        and checks["diff_first_half"] > 0
        and checks["diff_second_half"] > 0
        and table.loc["vol_target_mix", "max_drawdown"] > table.loc["control", "max_drawdown"]
    )
    return table, checks


def main():
    series = mix(load_prices(), strategies.vol_target)
    in_period = series[0].index >= DEV_START
    excess, hold, cash, invested = [s[in_period] for s in series]

    table, checks = compare(excess, hold, cash, invested)
    RESULTS.mkdir(exist_ok=True)
    table.to_csv(RESULTS / "round2.csv", float_format="%.4f")
    pd.Series(checks).to_csv(RESULTS / "round2_checks.csv", header=False)

    print(f"{len(excess)} days, {excess.index[0].date()} to {excess.index[-1].date()}")
    print(f"Cash earned {(1 + cash).prod() - 1:.2%} in total")
    print(table.round(4).to_string())
    for name, value in checks.items():
        print(f"{name}: {value if name == 'passes' else round(value, 3)}")


if __name__ == "__main__":
    main()
