# Roadmap

Where the Stochastic Market Engine is headed, one credible rung at a time.

## Done
- Real market data ingestion (`yfinance`) and GBM calibration from log returns.
- Risk metrics: Sharpe ratio, max drawdown (on real data and simulated paths).
- Fan-chart forecast anchored to a stock's real recent price.
- Unit tests for metrics and calibration; real README and dependency manifest.
- Backtester: moving-average crossover vs buy-and-hold, with next-day trading,
  costs, a train/test split, command-line flags and tests.
- Strategy experiments across seven funds, with rules fixed in advance and a
  one-time check on unseen dates.
- Walk-forward window selection, two extra stress periods, tests that try to
  break the engine, and tests that run automatically on every change.

## Next
1. **Stronger backtesting.** A paper record kept going forward, and cached
   price data for exact reruns.
2. **Options pricing.** European option pricer via Monte Carlo and Black-Scholes,
   with the Greeks. The highest-signal quant project.
3. **Portfolio layer.** Multi-asset simulation, correlation matrix, and a
   Markowitz efficient frontier (consider `PyPortfolioOpt` / `Riskfolio-Lib`).
4. **Packaging polish.** Type hints throughout and `pyproject.toml`.

## Later
- Alternative models beyond GBM (jump diffusion, stochastic volatility) to show
  awareness of GBM's limits.
- Value-at-Risk and Conditional VaR alongside drawdown.
