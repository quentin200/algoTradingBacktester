import itertools

from strategies.moving_average import SMA
from backtester.engine import backtest
from backtester.metrics import calculate_metrics

def grid_search(data, sma_short_list, sma_long_list, sl_list, tp_list, fee=0):
    results = []
    for sma_short, sma_long, sl, tp in itertools.product(sma_short_list, sma_long_list, sl_list, tp_list):
        if sma_short >= sma_long:
            continue # skip invalid combinations
        df = data[["Close"]].copy(deep=True)
        df = SMA(df, sma_short, sma_long)
        df, _ = backtest(df, 10000, sl, tp, fee)
        metrics = calculate_metrics(df)
        results.append({
            "sma short": sma_short,
            "sma long": sma_long,
            "stop loss": sl,
            "take profit": tp,
            "sharpe ratio": metrics["sharpe_ratio"],
            "total return": metrics["total_return"],
        })
    return results

def get_best(results):
    return max(results, key=lambda x: x["sharpe ratio"])