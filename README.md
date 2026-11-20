# Algorithmic Trading Backtester

A backtesting engine for trading strategies on historical stock data, with a Streamlit interface to run tests, compare stocks and tune parameters.

**Live demo:** https://quentin-algotrading-backtester.streamlit.app

## What it does

- Backtests a moving-average crossover strategy (long only) on any ticker available on Yahoo Finance
- Stop-loss, take-profit and trading fees (0.1% per side)
- Metrics: total return vs buy-and-hold, Sharpe ratio, annualized volatility, max drawdown, trade log
- Grid search over 480 parameter combinations (SMA windows, stop-loss, take-profit)
- Runs the same strategy across a sample of S&P 500 stocks or a single sector, and against SPY

## How a trade is simulated

1. The signal is computed from closing prices (short SMA above long SMA).
2. The signal is shifted by one day, so the engine only acts on information available the day before.
3. Positions are entered and exited at the daily close. A position earns the next day's return, not the return of the day it was opened.
4. Fees are charged on entry and on exit.

## A bug worth mentioning

The first version of the engine credited a stock's daily return on the day the position was opened, even though the trade happened at the close. That is look-ahead bias: the strategy was earning a move it could not have known about.

On a 1-year test over 81 S&P 500 stocks (SMA 10/20), fixing it dropped the average Sharpe ratio from **1.25 to -0.22**. The strategy went from beating the market on 56% of stocks to 20%. Most of the "edge" came from the bug.

`tests/test_engine.py` includes a test for this case so it cannot come back.

## Limitations

- `SP500.csv` is an old list of constituents (around 2018). Delisted tickers are skipped, and companies added since are missing.
- Execution at the close with no slippage, and fees are a flat percentage.
- The grid search optimizes and evaluates on the same data, so the best parameters are overfit. Out-of-sample validation is the next step.
- Data comes from Yahoo Finance through `yfinance`, which can rate-limit large runs.

## Run it locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

streamlit run app/app.py   # web app
python main.py             # single backtest on AAPL
pytest                     # tests
```

## Project structure

```
app/app.py                  Streamlit interface
backtester/engine.py        backtest loop (positions, fees, stop-loss, take-profit)
backtester/metrics.py       return, Sharpe, volatility, drawdown
backtester/grid_search.py   parameter search
backtester/multi_stock.py   multi-ticker runs
strategies/moving_average.py
tests/test_engine.py
```

## Next steps

- Train/test split for the grid search
- More strategies behind a common interface (RSI, momentum)
- Local cache for downloaded price data

---

Quentin Canaguier, Mathematics and Computer Science at McGill University
