"""Backtester: moving-average crossover vs buy-and-hold."""

import pandas as pd
import matplotlib.pyplot as plt
import argparse
from data import fetch_close_prices
from metrics import simple_returns, sharpe_ratio, max_drawdown

def crossover_signal(prices, short_window, long_window):
    """Generate a signal for moving average crossover strategy."""
    if short_window <= 0 or long_window <= 0 or short_window >= long_window:
        raise ValueError(
            "Windows must be positive and short_window must be less than long_window."
        )
    short_ma = pd.Series(prices).rolling(short_window).mean()
    long_ma = pd.Series(prices).rolling(long_window).mean()
    signal = (short_ma > long_ma).astype(int)
    return signal

def backtest(prices, strategy, cost_rate, **strategy_params):
    """Apply a signal strategy to prices and return net daily returns."""
    returns = pd.Series(simple_returns(prices))
    signal = pd.Series(strategy(prices, **strategy_params))
    position = signal.shift(1).fillna(0)
    aligned_position = position.iloc[1:].reset_index(drop=True)
    strategy_returns = aligned_position * returns
    trades = aligned_position.diff().fillna(0).abs()
    cost = trades * cost_rate
    return strategy_returns - cost

def evaluate(daily_returns):
    """Convert daily returns to an equity curve and calculate key performance metrics."""
    daily_returns = pd.Series(daily_returns)
    equity_curve = pd.concat(
        [pd.Series([1.0]), (1 + daily_returns).cumprod()],
        ignore_index=True,
    )
    total_return = equity_curve.iloc[-1] - 1
    sharpe = sharpe_ratio(daily_returns)
    drawdown = max_drawdown(equity_curve)
    return {
        "total_return": total_return,
        "sharpe": sharpe,
        "max_drawdown": drawdown,
    }

def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Backtester for moving-average crossover strategy.")
    parser.add_argument("--ticker", default="SPY", help="Stock ticker symbol")
    parser.add_argument("--short", type=int, default=50, help="Short-term moving average window")
    parser.add_argument("--long", type=int, default=200, help="Long-term moving average window")
    parser.add_argument("--cost", type=float, default=0.001, help="Transaction cost rate per trade")
    parser.add_argument("--start", default="2011-01-01", help="Start date for data download")
    parser.add_argument("--end", default="2026-01-01", help="End date for data download")
    parser.add_argument("--output", default="equity_curve.png", help="File path to save the equity curve plot")
    args = parser.parse_args(argv)
    if args.short <= 0 or args.long <= 0 or args.short >= args.long:
        parser.error("Window sizes must be positive, and --short must be less than --long.")
    return args

if __name__ == "__main__":
    args = parse_args()

    # settings
    ticker = args.ticker
    short_window = args.short
    long_window = args.long
    cost_rate = args.cost
    start = args.start  # optional start date for data download

    # load data
    close_prices = fetch_close_prices(ticker, start=start, end=args.end)
    print("Loaded", len(close_prices), "days of data for", ticker)

    # calculate returns
    returns = pd.Series(simple_returns(close_prices))
    net_strategy_returns = backtest(close_prices, crossover_signal, cost_rate, short_window=short_window, long_window=long_window)

    # equity curves and strategy metrics
    strategy_equity = (1 + net_strategy_returns).cumprod()
    buy_and_hold_equity = (1 + returns).cumprod()
    strategy_return = strategy_equity.iloc[-1] - 1
    strategy_sharpe = sharpe_ratio(net_strategy_returns)
    strategy_drawdown = evaluate(net_strategy_returns)["max_drawdown"]

    # buy-and-hold metrics
    bh_return = buy_and_hold_equity.iloc[-1] - 1
    bh_sharpe = sharpe_ratio(returns)
    bh_drawdown = evaluate(returns)["max_drawdown"]

    print(f"Total return: {strategy_return:.2%}")
    print(f"Sharpe ratio: {strategy_sharpe:.2f}")
    print(f"Max drawdown: {strategy_drawdown:.2%}")

    print(f"Buy-and-hold return: {bh_return:.2%}")
    print(f"Buy-and-hold Sharpe ratio: {bh_sharpe:.2f}")
    print(f"Buy-and-hold Max drawdown: {bh_drawdown:.2%}")

    # plot equity curves
    plt.plot(strategy_equity, label="Strategy Equity")
    plt.plot(buy_and_hold_equity, label="Buy-and-Hold Equity")
    plt.title(f"{ticker} Moving Average Crossover vs Buy-and-Hold")
    plt.xlabel("Trading Days Since Start")
    plt.ylabel("Value of $1")
    plt.legend()
    plt.savefig(args.output)
    

    split = int(0.7 * len(returns))
    print(f"Training period: {split} days, Testing period: {len(returns) - split} days")

    strategy_train_metrics = evaluate(net_strategy_returns.iloc[:split])
    strategy_test_metrics = evaluate(net_strategy_returns.iloc[split:])
    buy_and_hold_train_metrics = evaluate(returns.iloc[:split])
    buy_and_hold_test_metrics = evaluate(returns.iloc[split:])
    print(
        f"Strategy Training: Return={strategy_train_metrics['total_return']:.2%}, "
        f"Sharpe={strategy_train_metrics['sharpe']:.2f}, "
        f"Drawdown={strategy_train_metrics['max_drawdown']:.2%}"
    )
    print(
        f"Strategy Testing: Return={strategy_test_metrics['total_return']:.2%}, "
        f"Sharpe={strategy_test_metrics['sharpe']:.2f}, "
        f"Drawdown={strategy_test_metrics['max_drawdown']:.2%}"
    )
    print(
        f"Buy-and-Hold Training: Return={buy_and_hold_train_metrics['total_return']:.2%}, "
        f"Sharpe={buy_and_hold_train_metrics['sharpe']:.2f}, "
        f"Drawdown={buy_and_hold_train_metrics['max_drawdown']:.2%}"
    )
    print(
        f"Buy-and-Hold Testing: Return={buy_and_hold_test_metrics['total_return']:.2%}, "
        f"Sharpe={buy_and_hold_test_metrics['sharpe']:.2f}, "
        f"Drawdown={buy_and_hold_test_metrics['max_drawdown']:.2%}"
    )

    #train
    window_pairs = [(20, 50), (50, 200), (100, 300)]
    best_sharpe = float("-inf")
    best_pair = None
    for short, long in window_pairs:
        candidate_returns = backtest(close_prices, crossover_signal, cost_rate, short_window=short, long_window=long)
        sharpe = sharpe_ratio(candidate_returns.iloc[:split])
        print(f"Short MA: {short}, Long MA: {long}, Sharpe: {sharpe:.2f}")
        if sharpe > best_sharpe:
            best_sharpe = sharpe
            best_pair = (short, long)
    

    print(f"Best pair: {best_pair}, Best Sharpe: {best_sharpe:.2f}")

    best_strategy_returns = backtest(
        close_prices, crossover_signal, cost_rate, short_window=best_pair[0], long_window=best_pair[1]
    )
    best_train_metrics = evaluate(best_strategy_returns.iloc[:split])
    best_test_metrics = evaluate(best_strategy_returns.iloc[split:])
    print(
        f"Best pair {best_pair} Sharpe: "
        f"Train={best_train_metrics['sharpe']:.2f}, "
        f"Test={best_test_metrics['sharpe']:.2f}"
    )
    print(
        f"Test Sharpe comparison: Best pair={best_test_metrics['sharpe']:.2f}, "
        f"50/200={strategy_test_metrics['sharpe']:.2f}, "
        f"Buy and Hold={buy_and_hold_test_metrics['sharpe']:.2f}"
    )
