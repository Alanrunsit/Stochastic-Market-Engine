"""Score the volatility-targeting claim on two periods not used before.

    python -m experiments.stress
"""

import numpy as np
import pandas as pd
import yfinance as yf

from backtest import evaluate
from experiments import strategies
from experiments.holdout import verdict
from experiments.round2 import CASH, compare, mix
from experiments.run import RESULTS, TICKERS
from metrics import TRADING_DAYS

YIELD = "^IRX"  # 13-week Treasury bill yield, in percent a year

# name: (load from, score from, stop before)
PERIODS = {
    "2005-2008": ("2004-01-01", "2005-01-01", "2009-01-01"),
    "2026": ("2025-01-01", "2026-01-01", "2026-12-24"),
}


def load_with_yield(start, end):
    """Fund prices on shared days, plus a cash series built from the yield.

    The cash column uses the same name as in round 2 so `mix` can read it.
    """
    frame = yf.download(
        TICKERS + [YIELD], start=start, end=end, progress=False, auto_adjust=True
    )["Close"]
    prices = frame[TICKERS].dropna()
    if prices.empty or frame[YIELD].isna().all():
        raise RuntimeError(f"Missing data between {start} and {end}")
    rate = frame[YIELD].ffill().reindex(prices.index).ffill().bfill() / 100
    # Today's cash return is set by yesterday's yield.
    daily = rate.shift(1).fillna(rate.iloc[0]) / TRADING_DAYS
    return prices.assign(**{CASH: 100 * (1 + daily).cumprod()})


def matched_share(hold, cash, drop):
    """Smallest fixed share of the mix that falls at least as far as `drop`."""
    for share in np.arange(0, 101) / 100:
        result = evaluate(hold * share + cash)
        if result["max_drawdown"] <= drop + 1e-12:  # allow rounding error
            break
    return float(share), result


def score_claim(excess, hold, cash, invested):
    table, checks = compare(excess, hold, cash, invested)
    candidate = table.loc["vol_target_mix"]
    share, same_drop = matched_share(hold, cash, candidate["max_drawdown"])
    drop_test = verdict(candidate["max_drawdown"], table.loc["control", "max_drawdown"])
    earns_more = bool(candidate["total_return"] > same_drop["total_return"])
    return table, {
        "days": len(excess),
        "average_invested": checks["average_invested"],
        "sharpe_diff": checks["sharpe_diff"],
        "drop_test": drop_test,
        "matched_share": share,
        "matched_share_return": same_drop["total_return"],
        "earns_more_than_matched": earns_more,
        "holds_up": drop_test == "confirmed" and earns_more,
    }


def main(results=RESULTS):
    output = results / "stress.csv"
    if output.exists():
        raise SystemExit("These periods have already been run. See " + str(output))

    tables, checks = [], []
    for name, (load_from, score_from, end) in PERIODS.items():
        series = mix(load_with_yield(load_from, end), strategies.vol_target)
        keep = series[0].index >= score_from
        table, check = score_claim(*[s[keep] for s in series])
        tables.append(table.assign(period=name))
        checks.append({"period": name, **check})

    results.mkdir(exist_ok=True)
    pd.concat(tables).to_csv(output, float_format="%.4f")
    pd.DataFrame(checks).to_csv(results / "stress_checks.csv", index=False, float_format="%.4f")
    print(pd.concat(tables).round(4).to_string())
    print(pd.DataFrame(checks).set_index("period").T.to_string())


if __name__ == "__main__":
    main()
