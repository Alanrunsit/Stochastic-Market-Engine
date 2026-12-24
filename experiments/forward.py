"""Forward paper test of the frozen volatility-targeting rule. No money involved.

    python -m experiments.forward

Shows the rule's current target weights and, once there is data after the start
date, how it has done against holding. Do not change the rule while this runs.
"""

from datetime import date

from experiments import strategies
from experiments.round2 import CASH, mix
from experiments.stress import load_with_yield, score_claim

FORWARD_START = "2026-12-28"
LOAD_FROM = "2026-09-01"  # enough earlier days to measure volatility
MIN_DAYS = 20


def target_weights(prices):
    """Share of the portfolio in each fund at the latest close."""
    funds = prices.columns.drop(CASH)
    return {
        t: float(strategies.vol_target(prices[t].to_numpy()).iloc[-1]) / len(funds)
        for t in funds
    }


def report(prices):
    lines = [f"Target weights from the close of {prices.index[-1].date()}:"]
    weights = target_weights(prices)
    lines += [f"  {ticker}: {weight:.1%}" for ticker, weight in weights.items()]
    lines.append(f"  cash: {1 - sum(weights.values()):.1%}")

    series = mix(prices, strategies.vol_target)
    keep = series[0].index >= FORWARD_START
    days = int(keep.sum())
    if days < MIN_DAYS:
        lines.append(f"{days} forward days so far. Results appear after {MIN_DAYS}.")
    else:
        table, _ = score_claim(*[s[keep] for s in series])
        lines.append(f"{days} forward days. Too short to judge before about 250.")
        lines.append(table.round(4).to_string())
    return "\n".join(lines)


def main():
    # Stop before today so an unfinished trading day is never used.
    end = date.today()
    print(report(load_with_yield(LOAD_FROM, str(end))))


if __name__ == "__main__":
    main()
