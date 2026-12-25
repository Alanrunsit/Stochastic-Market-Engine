"""How sensitive is the round 2 result to its settings? Development data only.

    python -m experiments.robustness
"""

from functools import partial

import pandas as pd

from experiments import strategies
from experiments.round2 import compare, load_prices, mix
from experiments.run import DEV_START, RESULTS

TARGETS = [0.10, 0.15, 0.20]
WINDOWS = [10, 20, 60]
COSTS = [0.001, 0.003]


def grid(prices, score_from=DEV_START):
    rows = []
    for cost in COSTS:
        for target in TARGETS:
            for window in WINDOWS:
                rule = partial(strategies.vol_target, target=target, window=window)
                series = mix(prices, rule, cost_rate=cost)
                keep = series[0].index >= score_from
                table, checks = compare(*[s[keep] for s in series])
                drops = table["max_drawdown"]
                rows.append(
                    {
                        "cost_bps": round(cost * 10_000),
                        "target": target,
                        "window": window,
                        "sharpe_diff": checks["sharpe_diff"],
                        "drop_gap": drops["vol_target_mix"] - drops["control"],
                        "average_invested": checks["average_invested"],
                    }
                )
    return pd.DataFrame(rows)


def main():
    results = grid(load_prices())
    RESULTS.mkdir(exist_ok=True)
    results.to_csv(RESULTS / "robustness.csv", index=False, float_format="%.4f")
    print(results.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
