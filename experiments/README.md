# Strategy experiments

Question: can a simple, long-only timing rule beat buy-and-hold on
risk-adjusted return, after costs, across several markets?

## Rules, written before the first run

- **Measure.** Sharpe ratio after a 10 bps cost per unit of position change.
  Max drawdown and turnover are reported but do not decide.
- **Markets.** SPY, QQQ, IWM (US stocks), EFA, EEM (international stocks),
  TLT (long Treasuries), GLD (gold).
- **Development period.** 2011-01-01 to 2021-06-29. Everything is designed and
  compared here. Earlier prices are used only to warm up the indicators.
- **Holdout period.** 2021-06-30 to 2025-12-31. At most one finalist is run on
  it, once. SPY's holdout has already been seen, so SPY does not count as new
  evidence there.
- **Passing bar.** A candidate passes development only if it beats
  buy-and-hold's Sharpe on at least 5 of the 7 markets and the median Sharpe
  difference is above zero.
- **Parameters.** Round 1 uses common textbook values, with no tuning.
- **Logging.** Every candidate that is run is recorded, including failures.
- **No trading.** This is research. Nothing here places or recommends trades.

## Known simplifications

Cash earns 0%, which counts against strategies that hold cash. There is no
slippage, spread or tax. The seven markets are correlated, so seven wins are
not seven independent pieces of evidence.

## Round 1 candidates

| Name            | Rule                                                        |
| --------------- | ----------------------------------------------------------- |
| crossover       | In when the 50-day average is above the 200-day (baseline)  |
| price_above_ma  | In when price is above its 200-day average                  |
| momentum        | In when price is above its level 252 days ago               |
| crossover_band  | 50/200 crossover, switching only beyond a 1% gap            |
| vol_target      | Hold less when 20-day volatility is above 15% a year        |
| trend_vol       | price_above_ma and vol_target together                      |

## Run

```bash
python -m experiments.run
```

## Round 2 rules, written before running it

Round 2 was chosen after seeing round 1, on the same development data.

- **Question.** Does volatility targeting improve an equal mix of the seven
  markets, compared with simply holding that mix?
- **One candidate.** Each market gets one seventh of the money and is scaled
  with `vol_target` at the round 1 settings (15% a year, 20 days). The rest
  sits in cash.
- **Cash.** Cash earns the return of BIL, a short-term Treasury fund. Sharpe is
  measured on returns above cash, for the strategy and the benchmark alike.
- **Benchmark.** The equal mix, rebalanced daily, fully invested.
- **Control.** The benchmark held at the candidate's average invested share.
- **Costs.** 10 bps per unit of change in the target position. The cost of
  rebalancing drifted weights is ignored on both sides.
- **Passing bar.** All three: Sharpe at least 0.10 above the benchmark, above it
  in both halves of the period, and a shallower worst drop than the control.
- **Uncertainty.** A block bootstrap range for the Sharpe difference is
  reported. It does not decide.

```bash
python -m experiments.round2
```

## Holdout rule, written before running it

- **Claim.** On 2021-06-30 to 2025-12-31, the seven-market mix with volatility
  targeting has a shallower worst drop than the control.
- **Status of the claim.** It is a new claim about risk, taken from what rounds 1
  and 2 showed. The candidate did not pass the Sharpe bar, and nothing here
  changes that result.
- **Settings.** Exactly round 2: same markets, weights, `vol_target` values,
  costs, cash fund, and a control at the candidate's average invested share.
- **Verdict.** Confirmed if the worst drop is at least 2 points shallower than
  the control's, rejected if at least 2 points deeper, otherwise a tie.
- **Also reported, not deciding.** Sharpe above cash and total return.
- **Once.** The script refuses to run again after it has saved a result.
- **Already seen.** SPY's prices for this period were looked at earlier in the
  project, so the mix is not completely unseen.

```bash
python -m experiments.holdout
```

## Later checks, written before running them

The claim and settings are unchanged: the seven-fund mix with `vol_target` at
15% and 20 days, and 10 bps costs.

**Unused periods.** 2005-2008, and 2026 up to 23 December. Neither has been
scored by these experiments, though SPY prices for part of 2026 were seen early
in the project, and everyone knows 2008 had a crash. Cash uses the 13-week
Treasury bill yield (`^IRX`), because BIL did not exist in 2005.

The claim holds up in a period only if both are true:

1. The worst drop is at least 2 points shallower than the control's (same
   average invested share).
2. It earns more than a fixed share of the mix with the same worst drop.

**Robustness.** On the development period only: targets of 10%, 15% and 20%,
windows of 10, 20 and 60 days, costs of 10 and 30 bps. This describes how
sensitive the result is. No setting will be picked from it.

**Forward test.** The same rule, scored on prices from 28 December 2026 onward.
It should not be judged before it has a full year of data.

```bash
python -m experiments.stress
python -m experiments.robustness
python -m experiments.forward
```

## Walk-forward test of the moving-average pairs (rules written before the run)

Question: if the window pair is re-chosen each year using only the past, does it
beat holding SPY?

- Candidates: 20/50, 50/200 and 100/300, the pairs in `backtest.py`.
- Each January from 2011 to 2025, pick the pair with the highest Sharpe over the
  previous 1,260 trading days and use it for that year.
- Trading costs of 10 basis points, including any switch between pairs.
- SPY data from 2004, cash earns 0%, as in `backtest.py`.

Predictions:

1. Walk-forward will not beat buy-and-hold on Sharpe over 2011 to 2025.
2. The chosen pair's edge over holding will be smaller the next year than it
   was in training.

This is not an unseen-data check. The crossover's results on most of these years
had already been looked at. It tests whether choosing on the past works.

`python -m experiments.lookahead` is a demonstration with no pass or fail: it
shows how results change when a trade is timed wrongly or a day later.
