"""One-time check of the drawdown claim on the holdout period.

    python -m experiments.holdout
"""

import pandas as pd

from experiments import strategies
from experiments.round2 import compare, load_prices, mix
from experiments.run import RESULTS

HOLDOUT_START = "2021-06-30"
HOLDOUT_END = "2026-01-01"  # exclusive
TIE = 0.02


def verdict(candidate_drop, control_drop):
    """Drops are negative, so a positive gap means the candidate fell less."""
    gap = candidate_drop - control_drop
    if gap >= TIE:
        return "confirmed"
    if gap <= -TIE:
        return "rejected"
    return "tie"


def main(results=RESULTS):
    output = results / "holdout.csv"
    if output.exists():
        raise SystemExit("The holdout has already been run. See " + str(output))

    series = mix(load_prices(end=HOLDOUT_END), strategies.vol_target)
    keep = series[0].index >= HOLDOUT_START
    excess, hold, cash, invested = [s[keep] for s in series]
    table, checks = compare(excess, hold, cash, invested)

    checks.pop("passes")  # round 2's Sharpe rule does not apply here
    checks["verdict"] = verdict(
        table.loc["vol_target_mix", "max_drawdown"],
        table.loc["control", "max_drawdown"],
    )
    results.mkdir(exist_ok=True)
    table.to_csv(output, float_format="%.4f")
    pd.Series(checks).to_csv(results / "holdout_checks.csv", header=False)

    print(f"{len(excess)} days, {excess.index[0].date()} to {excess.index[-1].date()}")
    print(table.round(4).to_string())
    for name, value in checks.items():
        print(f"{name}: {value if name == 'verdict' else round(value, 3)}")


if __name__ == "__main__":
    main()
