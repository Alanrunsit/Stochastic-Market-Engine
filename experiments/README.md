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
