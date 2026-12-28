# Stochastic Market Engine

[![tests](https://github.com/Alanrunsit/Stochastic-Market-Engine/actions/workflows/tests.yml/badge.svg)](https://github.com/Alanrunsit/Stochastic-Market-Engine/actions/workflows/tests.yml)

A Python project for testing trading rules and measuring risk on real stock
data. It has three parts:

- **[Backtester](#backtest-moving-average-crossover-vs-buy-and-hold).** Tests a
  moving-average strategy against buy-and-hold, with next-day trading and costs.
  On SPY from 2011 to 2025, buy-and-hold won.
- **[Experiments](#experiments-can-anything-beat-holding).** Simple rules across
  seven funds, with the pass mark written down before each round. No rule
  reliably added return.
- **[Monte Carlo forecast](#monte-carlo-forecast).** Calibrates a Geometric
  Brownian Motion (GBM) model on a stock's history, simulates one-year price
  paths and reports risk.

## Install

```bash
pip install -r requirements.txt
```

## Backtest: moving-average crossover vs buy-and-hold

`backtest.py` tests a simple trend-following strategy on real data and compares
it to buying SPY and holding it.

**Strategy.** Hold SPY when its short moving average is above its long one
(50 and 200 days by default), otherwise hold cash (cash earns 0%). The signal is
computed from each day's close, and the position it sets earns the next day's
move, never the same day's. This assumes the trade fills at that close. Every
change in position costs 10 basis points (0.1%).

**Design.** A strategy only returns a signal. The backtest engine handles the
one-day delay, trading costs and net returns, so a new strategy cannot forget
the delay. The delay does not protect against a strategy that reads future
prices while building its signal; [a separate test](#is-the-backtest-right)
checks for that.

**Data.** Daily adjusted SPY closes from `yfinance`, 3 January 2011 to
31 December 2025 (3,772 trading days). The dates are fixed so runs are
repeatable.

```bash
python backtest.py
```

This prints the metrics below and saves the chart to `equity_curve.png`. The
ticker, windows, cost, dates and chart path can all be changed:

```bash
python backtest.py --ticker QQQ --short 20 --long 50 --cost 0.002 --output qqq.png
```

Run `python backtest.py --help` for the full list.

![SPY moving-average crossover vs buy-and-hold](equity_curve.png)

### Results: full period, 2011 to 2025

| Strategy                  | Total return | Sharpe ratio | Max drawdown |
| ------------------------- | -----------: | -----------: | -----------: |
| 50/200-day crossover      |      276.77% |         0.71 |      -33.72% |
| Buy-and-hold SPY          |      601.62% |         0.84 |      -33.72% |

*10 bps per position change. Sharpe uses a risk-free rate of 0.*

Over the full period, buy-and-hold won: it earned more than twice as much and had
the higher Sharpe ratio. Both had the same worst drop.

### Train/test split

The first 70% of days (through June 2021) are used to choose the window pair.
The last 30% are used to check it.

| Window pair | Train Sharpe |
| ----------- | -----------: |
| 20/50       |         0.72 |
| 50/200      |         0.69 |
| 100/300     |         0.84 |

| Test period (mid-2021 to 2025) | Total return | Sharpe ratio | Max drawdown |
| ------------------------------ | -----------: | -----------: | -----------: |
| 50/200-day crossover           |       52.57% |         0.77 |      -18.76% |
| Buy-and-hold SPY               |       69.69% |         0.76 |      -24.50% |

The pair chosen on training data, 100/300, had a test Sharpe of 0.85. That looks
close to or slightly better than buy-and-hold (0.76), but it changed position
only twice in the test period. That is far too little to show an edge.

### Does the winner hold up?

Rerunning with a different start date (same end date) changes the answer:

| Data starts | Best pair on train | Train Sharpe | Test Sharpe | Buy-and-hold test Sharpe |
| ----------- | ------------------ | -----------: | ----------: | -----------------------: |
| 2010        | 100/300            |         0.70 |        0.94 |                     0.84 |
| 2011        | 100/300            |         0.84 |        0.85 |                     0.76 |
| 2012        | 20/50              |         0.91 |        0.22 |                     0.74 |
| 2013        | 20/50              |         0.78 |        0.36 |                     0.74 |

When the data starts in 2012 or 2013, the pair that looked best in training did
much worse than buy-and-hold afterwards. The choice of "best" windows is not
stable, so I do not treat any of these pairs as a working strategy. Try it with
`--start`.

### Choosing windows walk-forward

Instead of one train/test split, re-pick the pair every January using only the
previous five years, from 2011 to 2025. The two predictions were
[written down before the run](experiments/README.md) and both held.

| SPY, 2011 to 2025     | Total return | Sharpe ratio | Max drawdown |
| --------------------- | -----------: | -----------: | -----------: |
| Re-picked each year   |      369.98% |         0.84 |      -26.86% |
| Always 100/300        |      454.03% |         0.81 |      -33.72% |
| Buy-and-hold          |      608.87% |         0.85 |      -33.72% |

On the training years, the chosen pair's Sharpe beat holding by 0.09 on average.
In the year that followed, it trailed holding by 0.17. (Buy-and-hold differs
slightly from the first table because this one includes the first trading day's
move of 2011.)

```bash
python -m experiments.walkforward
```

### Limitations

- **One ticker.** This section reports SPY only. Other markets are covered
  under Experiments below.
- **Few trades.** Over the test period the 100/300 pair changed position twice
  and the 50/200 pair four times.
- **Seen test data.** The test results above have now been looked at, so they
  are no longer a clean check for any future changes to the strategy.
- **Simplified costs.** A flat 10 bps per position change, with no slippage,
  bid-ask spread or taxes.
- **Adjusted prices.** Yahoo revises adjusted prices as dividends are paid, so
  later runs may differ slightly.

### What I learned

**Python**

- `rolling(n).mean()` builds moving averages, and the first `n - 1` values are
  `NaN` because the window is not full yet.
- `shift(1)` moves a series down one row, so each day's position is the
  previous day's signal.
- `(1 + returns).cumprod()` compounds daily returns into an equity curve, the
  value of $1 over time.
- Functions return values, but storing the result under the function's own
  name (`sharpe_ratio = sharpe_ratio(...)`) overwrites the function. This is
  called name shadowing, and it breaks the second call.
- An `argparse` `default` fills in a value when a flag is not typed, so the
  code that uses it needs no extra `if`.
- Code outside `if __name__ == "__main__":` also runs when the file is
  imported. Parsing arguments there made `pytest` fail, because the parser read
  `pytest`'s own flags. Inside the guard, it only runs when the file is run
  directly.

**Concepts**

- **Lookahead bias.** A signal built from day `t`'s close cannot be traded until
  day `t + 1`. Multiplying it by day `t`'s return credits the strategy with a
  move that caused the signal, which makes a backtest look better than reality.
- **Separating strategy from engine.** Splitting one large function into a
  signal and a backtest engine lets each be changed and tested on its own.
- **Trading costs.** Costs apply only when the position changes, so faster
  windows pay more. The 20/50 pair changed position 75 times against 13 for
  50/200.
- **Overfitting.** The windows that did best in the past do not always do best
  later, and the choice of window has a large effect on the Sharpe ratio.
- **Risk-adjusted performance.** A higher return is not automatically better.
  Sharpe ratio and max drawdown show how much risk was taken to earn it.

## Experiments: can anything beat holding?

`experiments/` asks whether a simple long-only rule can beat buy-and-hold on
Sharpe ratio after costs, across seven funds: US stocks (SPY, QQQ, IWM),
international stocks (EFA, EEM), Treasuries (TLT) and gold (GLD). The rules for
judging each round were committed before it ran.

**Round 1: six rules, each market on its own, 2011 to mid-2021.** None passed.
The baseline 50/200 crossover beat holding on one market of seven. Volatility
targeting (holding less when recent swings are large) came closest, with a
median Sharpe difference of -0.02.

**Round 2: volatility targeting on an equal mix of all seven.** It did not pass
either: Sharpe 0.77 against 0.79 for holding the mix. Its worst drop was much
shallower (-14.1% against -24.0%).

**One-time check on unseen dates, mid-2021 to 2025.** The claim tested was
narrower: a shallower worst drop than a control that holds the same average
amount at all times.

| Seven-fund mix            | Sharpe above cash | Total return | Worst drop |
| ------------------------- | ----------------: | -----------: | ---------: |
| With volatility targeting |              0.33 |        33.0% |     -20.8% |
| Holding the mix           |              0.39 |        41.9% |     -26.8% |
| Control (86% invested)    |              0.39 |        38.6% |     -23.2% |

The claim passed by a small margin: 2.4 points against a bar of 2. A follow-up
check, added after seeing this result, found that holding a fixed 77% of the mix
had about the same worst drop (-21.0%) and earned more (36.6%).

**Two more periods it had never been scored on.** A period counts only if the
drop is at least 2 points shallower than the control's *and* the rule earns more
than a fixed share with the same worst drop.

| Period    | Worst drop: rule | Worst drop: control | Sharpe difference vs holding | Counts |
| --------- | ---------------: | ------------------: | ---------------------------: | ------ |
| 2005-2008 |           -17.2% |              -34.2% |                        +0.20 | yes    |
| 2026      |            -9.4% |              -10.8% |                        -0.20 | no     |

**Sensitivity.** Across 18 settings on the development period, the drop was
always shallower than the control's, but Sharpe was below holding in 16.

**Conclusion.** Volatility targeting helped a great deal in the 2008 crash and
little in recent years. It reduces risk in some markets; it did not reliably add
return, and no rule here is a strategy worth trading. Every step, including the
failures, is in [`experiments/RESULTS.md`](experiments/RESULTS.md), and the rules
are in [`experiments/README.md`](experiments/README.md).

![How far below its peak the seven-fund mix was, with and without volatility targeting](experiments/figures/drawdown.png)

*A picture of the results above, not a new test. It shows that most of the gap
comes from 2008 and 2020.*

A forward paper test of the same rule started on 28 December 2026. It is too
early to report results.

```bash
python -m experiments.run
python -m experiments.round2
python -m experiments.robustness
python -m experiments.forward
```

## Is the backtest right?

A backtest is easy to get wrong in ways that make it look good, so the tests try
to break this one:

- A second engine, written as a plain day-by-day loop, has to agree with it on
  20 random price series.
- For each strategy, later prices are scrambled and every earlier signal has to
  stay the same. The check is also run on a strategy that deliberately reads
  tomorrow's price, to confirm it gets caught.
- The walk-forward choice for a year must not change when that year's prices do.

What mistimed trades look like on SPY, 2011 to 2025
(`python -m experiments.lookahead`):

| 50/200 crossover                          | Sharpe ratio | Total return |
| ----------------------------------------- | -----------: | -----------: |
| Today's close earns today's move (wrong)  |         0.74 |         300% |
| As built                                  |         0.71 |         277% |
| Trading one day later                     |         0.69 |         264% |
| A signal that reads tomorrow's price      |         8.10 |   28,858,435% |

A slow crossover barely depends on timing. The last row is a different rule, one
that is invested only when tomorrow closes higher, and it shows why a result
that looks too good should be treated as a bug.

## Monte Carlo forecast

- **Calibrates on real data.** Pulls a ticker's history with `yfinance` and
  estimates annual drift (`mu`) and volatility (`sigma`) from its daily log
  returns.
- **Simulates forward.** Runs a vectorized GBM Monte Carlo of many price paths
  over a one-year horizon (daily steps).
- **Scores risk.** Computes the Sharpe ratio and maximum drawdown on the real
  history, plus the median simulated max drawdown across paths.
- **Visualizes it.** Draws a fan chart of the simulated paths anchored to the
  stock's recent real price, with percentile bands and a "today" line.

### Usage

```bash
python main.py
```

Then pick option **1** and enter a ticker (e.g. `AAPL`). The tool prints the
calibrated parameters and risk metrics, then opens the forecast chart.

Menu:

1. Forecast a real stock (Monte Carlo + risk metrics)
2. Explore risk levels (learning demo)
3. Compare two risk levels side-by-side
4. Quit

Menu option 2 is an interactive learning demo (a risk-level slider) for
building intuition about volatility.

### Methodology

GBM models the price as `S_t = S_0 * exp((mu - 0.5*sigma^2)*t + sigma*W_t)`.
Calibration inverts the daily log returns:

- `sigma_annual = std(log_returns) * sqrt(252)`
- `mu_annual = mean(log_returns) * 252 + 0.5 * sigma_annual^2`

Metrics:

- **Sharpe ratio** = `mean(excess returns) / std(excess returns) * sqrt(252)`
- **Max drawdown** = the largest peak-to-trough drop along a price path.

## Tests

```bash
python -m pytest
```

## Project layout

```
data.py         real-data fetch + GBM calibration
engine.py       vectorized GBM Monte Carlo simulation
metrics.py      Sharpe ratio, max drawdown, returns
backtest.py     moving-average crossover vs buy-and-hold backtest
visualizer.py   fan charts and the real-history overlay
experiments/    strategy tests across seven funds, with rules and results
main.py         CLI: analytics mode + learning demo
tests/          unit tests for the metrics, calibration, backtest and CLI
```

See `ROADMAP.md` for where this is headed (walk-forward testing, options
pricing, portfolio optimization).

## Disclaimer

This is an educational modeling tool, not investment advice. GBM assumes
constant volatility and normal returns, which real markets violate.
