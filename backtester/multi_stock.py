import pandas as pd
import yfinance as yf

from strategies.moving_average import SMA
from backtester.engine import backtest
from backtester.metrics import calculate_metrics

def run_multi_stock_backtest(tickers, period, sma_short, sma_long, stopLoss, takeProfit, fee):
    results = []
    for ticker in tickers:
        data = yf.download(ticker, period=period, progress=False)
        if len(data)<=sma_long:  # Check if data is sufficient for the long SMA
            print(f"Skipping {ticker}, not enough data")
            continue
        df = data.copy()
        df = SMA(df, sma_short, sma_long)
        df, _ = backtest(df, 10000, stopLoss, takeProfit, fee)
        metrics = calculate_metrics(df)
        results.append({
            "ticker": ticker,
            "return": metrics["total_return"],
            "market": metrics["market_return"],
            "excess": metrics["excess_return"],
            "sharpe": metrics["sharpe_ratio"],
            "drawdown": metrics["max_drawdown"]
        })
    return pd.DataFrame(results)
