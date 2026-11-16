import pandas as pd
import pytest 

from backtester.engine import backtest

CAPITAL = 10000

def make_data(closes, signals):
    df = pd.DataFrame({
        "Close": closes,
        "Signal": signals
    })
    return df

def test_no_signal_means_no_trades():
    closes = [100, 105, 95, 110]
    signals = [0, 0, 0, 0]
    df = make_data(closes, signals)
    df, trades = backtest(df, CAPITAL, stopLoss=0, takeProfit=0)
    assert len(trades) == 0
    assert df["portfolio"].iloc[-1] == CAPITAL

def test_single_trade_return():
    closes = [100, 100, 110, 121, 121]
    signals = [1, 1, 1, 0, 0]
    df = make_data(closes, signals)
    df, trades = backtest(df, CAPITAL, stopLoss=0, takeProfit=0)
    
    assert len(trades) == 1
    assert trades[0]["return"] == pytest.approx(0.21)
    assert df["portfolio"].iloc[-1] == pytest.approx(CAPITAL * 1.21)
    assert df["trades"].iloc[-1] == 1

def test_no_return_credited_on_entry_day():
    closes = [100, 150, 150, 150]
    signals = [1, 1, 0, 0]
    df = make_data(closes, signals)
    df, trades = backtest(df, CAPITAL, stopLoss=0, takeProfit=0)
    
    assert trades[0]["entry_price"]==150
    assert df["portfolio"].iloc[1] == pytest.approx(CAPITAL)  # No return credited on entry day
