# Experiment log

## Round 1 (24 December 2026)

Development period only, 2011-01-01 to 2021-06-29 (2,639 days). Six
candidates, seven markets. Full numbers: `results/round1.csv`.

| Candidate      | Markets beaten (of 7) | Median Sharpe difference | Median drawdown change | Passes |
| -------------- | --------------------: | -----------------------: | ---------------------: | ------ |
| crossover      |                     1 |                    -0.26 |             -1 points  | no     |
| price_above_ma |                     0 |                    -0.11 |             +5 points  | no     |
| momentum       |                     0 |                    -0.27 |             +2 points  | no     |
| crossover_band |                     1 |                    -0.27 |              0 points  | no     |
| vol_target     |                     2 |                    -0.02 |            +11 points  | no     |
| trend_vol      |                     0 |                    -0.19 |            +10 points  | no     |

A positive drawdown change means a shallower worst drop than buy-and-hold.

**No candidate passed, so the holdout has not been used.**

### What the round shows

- No trend rule beat buy-and-hold's Sharpe on a typical market in this period.
- Volatility targeting came close on Sharpe (median -0.02) and had a shallower
  worst drop, but earned less in total return on all seven markets.

### Control for volatility targeting

This check was added after seeing the results, so treat it as exploratory.
Holding less of anything shrinks drawdowns, so `vol_target` was compared with
holding a fixed fraction equal to its own average exposure.

| Market | Average invested | vol_target worst drop | Fixed fraction worst drop |
| ------ | ---------------: | --------------------: | ------------------------: |
| SPY    |              91% |                -16.3% |                    -31.2% |
| QQQ    |              86% |                -15.1% |                    -24.9% |
| IWM    |              84% |                -23.2% |                    -35.4% |
| EFA    |              89% |                -23.2% |                    -30.8% |
| EEM    |              80% |                -39.5% |                    -31.2% |
| TLT    |              95% |                -20.9% |                    -20.4% |
| GLD    |              92% |                -42.6% |                    -42.4% |

The improvement is real on four stock markets (SPY, QQQ, IWM, EFA), absent on
bonds and gold, and reversed on emerging markets. The stock markets are
correlated, so this is weaker evidence than four separate results.

## Round 2 (24 December 2026)

Equal mix of the seven markets, 2011-01-03 to 2021-06-29 (2,640 days, one more
than round 1 because the first return runs from the last close of 2010). Cash
earned 4.61% in total. Rules were committed before the run.

| Portfolio                    | Sharpe above cash | Total return | Worst drop |
| ---------------------------- | ----------------: | -----------: | ---------: |
| Mix with volatility targeting|              0.77 |       106.5% |     -14.1% |
| Holding the mix              |              0.79 |       178.5% |     -24.0% |
| Control (88% of the mix)     |              0.79 |       150.0% |     -21.3% |

Sharpe difference: -0.02 (first half -0.09, second half +0.08). The bootstrap
range is -0.21 to +0.17.

**Result: did not pass.** Sharpe did not improve. The holdout has not been used.

### What the round shows

- On Sharpe, volatility targeting cannot be told apart from holding.
- The worst drop was much shallower than the control's, as in round 1 on the
  stock markets.

### Extra check, added after seeing the result

A fixed 58% of the mix has about the same worst drop (-14.3%) and returned
88.5%, against 106.5% for volatility targeting. This points the same way, but a
worst drop is a single event on a single price history, so it is weak evidence.

## Holdout (24 December 2026), run once

Claim: volatility targeting on the seven-market mix has a shallower worst drop
than the control. Period: 2021-06-30 to 2025-12-31 (1,132 days). The rule was
committed before the run.

| Portfolio                     | Sharpe above cash | Total return | Worst drop |
| ----------------------------- | ----------------: | -----------: | ---------: |
| Mix with volatility targeting |              0.33 |        33.0% |     -20.8% |
| Holding the mix               |              0.39 |        41.9% |     -26.8% |
| Control (86% of the mix)      |              0.39 |        38.6% |     -23.2% |

**Verdict: confirmed, narrowly.** The worst drop was 2.4 points shallower than
the control's, against a bar of 2.0. In development the gap was 7.2 points.

Sharpe was lower than holding (difference -0.05, bootstrap range -0.21 to
+0.09), and so was total return.

### Extra check, added after seeing the result

A fixed 77% of the mix had about the same worst drop (-21.0%) and returned
36.6%, against 33.0% for volatility targeting. In development this check favored
volatility targeting; here it does not.

## Conclusion

No candidate beat holding on Sharpe. Volatility targeting passed the narrow
drawdown rule on the holdout, but simply holding less did about as well. This is
not evidence of a strategy worth trading. The holdout is now used up, so later
changes cannot be checked against it.

## Unused periods (24 December 2026), run once

Rules were committed before the run. Same seven-fund mix and settings.

| Period    | Sharpe difference | Worst drop: rule | Worst drop: control | Same-drop fixed share returned | Rule returned | Holds up |
| --------- | ----------------: | ---------------: | ------------------: | -----------------------------: | ------------: | -------- |
| 2005-2008 |             +0.20 |           -17.2% |              -34.2% |                17.0% (40% in)  |         26.9% | yes      |
| 2026      |             -0.20 |            -9.4% |              -10.8% |                 4.0% (70% in)  |          1.6% | no       |

2005-2008 is the strongest result in the project. It is also one crash, chosen
knowing that it happened.

## Robustness (development period)

18 settings: targets of 10/15/20%, windows of 10/20/60 days, costs of 10/30 bps.

- The worst drop was shallower than the control's in all 18 (by 2.2 to 8.0
  points).
- Sharpe was below holding in 16 of 18, and in all nine at 30 bps.

## Forward test

Started. The rule is scored on prices from 28 December 2026 onward. No results
until there are 20 trading days, and no judgement before about a year.

## Where this leaves the claim

| Period                  | Shallower drop than control | Beat holding less with the same drop |
| ----------------------- | --------------------------- | ------------------------------------ |
| 2005-2008               | yes, by 17 points           | yes                                  |
| 2011 to mid-2021 (dev.) | yes, by 7 points            | yes (checked after the fact)         |
| mid-2021 to 2025        | yes, by 2.4 points          | no (checked after the fact)          |
| 2026                    | tie (1.3 points)            | no                                   |

Volatility targeting is a risk control that helped a great deal in one crash and
little in recent years. It is not a way to earn more. A guess to test going
forward: it helps most when a fall builds up over months, because there is time
to reduce the position.

## Walk-forward test of the moving-average pairs

Run once after the rules were committed. SPY, 2011 to 2025.

|                  | Total return | Sharpe | Worst drop |
| ---------------- | -----------: | -----: | ---------: |
| Walk-forward     |       370.0% |   0.84 |     -26.9% |
| Always 20/50     |       149.6% |   0.59 |     -29.6% |
| Always 50/200    |       261.5% |   0.67 |     -33.7% |
| Always 100/300   |       454.0% |   0.81 |     -33.7% |
| Buy and hold     |       608.9% |   0.85 |     -33.7% |

- Prediction 1 held, barely: Sharpe 0.840 against 0.849 for holding.
- Prediction 2 held: the chosen pair's edge over holding averaged +0.09 in
  training and -0.17 the next year.
- The chosen pair was the next year's best, or tied for it, in 8 of 15 years.
  Picking at random would average about 6.7, given the ties.
- The shallower drop was not one of the predictions, so it is noted and not
  claimed.

## Lookahead demonstration

SPY, 2011 to 2025. No pass or fail. Full output in `results/lookahead.csv`.

- Using today's signal on today's move raised the 50/200 Sharpe from 0.71 to
  0.74, and vol targeting from 0.91 to 0.99.
- Trading one day later lowered them to 0.69 and 0.90.
- A signal that reads tomorrow's price scored 8.10 through the same engine.
