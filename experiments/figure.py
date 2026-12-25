"""Draw how far below its peak each version of the seven-fund mix was.

    python -m experiments.figure

A picture of results already logged. It is not a new test.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from experiments import strategies
from experiments.round2 import mix
from experiments.stress import load_with_yield

OUTPUT = Path(__file__).parent / "figures" / "drawdown.png"
INK, MUTED, GRID, BAND = "#191919", "#666666", "#e7e7e7", "#f2f2f2"
COLORS = {"Volatility targeting": "#257de0", "Holding the mix": "#f47230"}

# shaded stretches: (first day, last day, label). Unshaded gaps were not scored.
PERIODS = [
    ("2005-01-01", "2008-12-31", "2005-2008\nscored later"),
    ("2011-01-01", "2021-06-29", "2011 to mid-2021\nused to build the rule"),
    ("2021-06-30", "2025-12-31", "mid-2021 to 2025\nholdout"),
    ("2026-01-01", "2026-12-23", "2026"),
]


def drawdown(returns):
    """Distance below the highest value so far, counting the starting $1."""
    equity = (1 + returns).cumprod()
    return equity / equity.cummax().clip(lower=1.0) - 1


def draw(series, output=OUTPUT):
    figure, axes = plt.subplots(figsize=(11, 4.8), dpi=150)

    for index, (first, last, label) in enumerate(PERIODS):
        first, last = pd.Timestamp(first), pd.Timestamp(last)
        if index % 2 == 0:
            axes.axvspan(first, last, color=BAND, linewidth=0)
        axes.text(first + (last - first) / 2, 0.8, label, ha="center", va="bottom",
                  fontsize=8, color=MUTED)

    for name, returns in series.items():
        values = drawdown(returns) * 100
        axes.plot(values, label=name, color=COLORS[name], linewidth=1.4)
        axes.annotate(f"worst {values.min():.0f}%", (values.idxmin(), values.min()),
                      xytext=(8, -2), textcoords="offset points", fontsize=8, color=INK)

    axes.set_title("Seven-fund mix: how far below its peak", loc="left",
                   color=INK, fontsize=12, pad=12)
    lowest = min(drawdown(returns).min() for returns in series.values()) * 100
    axes.set_ylim(lowest - 3, 8)
    axes.yaxis.set_major_formatter(lambda value, _: f"{value:.0f}%" if value <= 0 else "")
    axes.xaxis.set_major_locator(mdates.YearLocator(2))
    axes.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axes.grid(axis="y", color=GRID, linewidth=0.6)
    axes.set_axisbelow(True)
    axes.tick_params(colors=MUTED, labelsize=9, length=0)
    for side in axes.spines.values():
        side.set_visible(False)
    axes.legend(frameon=False, loc="lower right", fontsize=9, labelcolor=INK)

    output.parent.mkdir(exist_ok=True)
    figure.tight_layout()
    figure.savefig(output)
    plt.close(figure)


def main():
    excess, hold, cash, _ = mix(
        load_with_yield("2004-01-01", "2026-12-24"), strategies.vol_target
    )
    keep = excess.index >= "2005-01-01"
    series = {
        "Holding the mix": (hold + cash)[keep],
        "Volatility targeting": (excess + cash)[keep],
    }
    draw(series)
    for name, returns in series.items():
        print(f"{name}: worst {drawdown(returns).min():.1%}")


if __name__ == "__main__":
    main()
