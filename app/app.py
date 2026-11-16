import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
import pandas as pd

import streamlit as st
import yfinance as yf
import matplotlib.pyplot as plt

from strategies.moving_average import SMA
from backtester.engine import backtest
from backtester.metrics import calculate_metrics
from backtester.grid_search import grid_search, get_best
from backtester.multi_stock import run_multi_stock_backtest

st.title("Backtesting App")

ticker = st.text_input("Enter Stock Ticker", "AAPL")

use_fees = st.checkbox("Include trading fees", value=False)

if use_fees:
    fee = 0.001 # 0.1% fee
else:
    fee = 0.0
st.write(f"Fees: {'ON' if use_fees else 'OFF'} ({fee*100:.2f}%)")


period = st.selectbox("Select data period", ["1y", "2y", "5y", "10y"], index=0)
col1, col2 = st.columns(2)
with col1:
    smaSmall = st.number_input("Short window for SMA", min_value=1, value=10)
with col2:
    smaLarge = st.number_input("Long window for SMA", min_value=1, value=20)
if smaSmall >= smaLarge:
    st.error("Short window must be less than long window.")
    st.stop()


stopLoss = st.slider("Stop Loss (%)", 0, 20, 0) / 100.0
takeProfit = st.slider("Take Profit (%)", 0, 20, 3) / 100.0

st.write(f"SMA : {smaSmall} / {smaLarge} | Stop Loss: {stopLoss*100:.0f}% | Take Profit: {takeProfit*100:.0f}%")


# to not redownload data every time we change parameters, we can cache the data
@st.cache_data
def load_data(ticker, period):
    return yf.download(ticker, period=period)

data = load_data(ticker, period)
if data.empty:
    st.error("Invalid ticker")
    st.stop()

data = SMA(data, smaSmall, smaLarge)
data, trades = backtest(data, 10000, stopLoss, takeProfit, fee)
metrics = calculate_metrics(data)

st.subheader("Backtest Results")

col3, col4, col5 = st.columns(3)
col3.metric("Total Return:", f"{metrics['total_return']:.2%}")
col4.metric("Market Return:", f"{metrics['market_return']:.2%}")
col5.metric("Excess Return:", f" {metrics['excess_return']:.2%}")

col6, col7, col8, col9 = st.columns(4)
col6.metric("Volatility:", f" {metrics['volatility']:.2%}")
col7.metric("Sharpe Ratio:", f" {metrics['sharpe_ratio']:.2f}")
col8.metric("Max Drawdown:", f" {metrics['max_drawdown']:.2%}")
col9.metric("Num of trades:", f" {metrics['trades']}")


# trades list

df_trades = pd.DataFrame(trades)

st.subheader("Trades")
st.dataframe(df_trades)

st.write(f"Average return per trade: {df_trades['return'].mean():.2%}")

# grid search
if st.button("Run Grid Search"):
    sma_short_list = [5, 10, 15, 19]
    sma_long_list = [20, 30, 50, 100]
    sl_list=[0, 0.01, 0.02, 0.03, 0.05, 0.1]
    tp_list=[0.01, 0.02, 0.03, 0.05, 0.1]

    with st.spinner("Running grid search..."):
        results = grid_search(data, sma_short_list, sma_long_list, sl_list, tp_list, fee)
        best_params = get_best(results)

    st.write("Best Parameters:")
    st.write(best_params)

# multi stock test
if st.button("Run Multi-Stock Backtest"):
    tickers = ["AAPL", "TSLA", "MSFT", "GOOGL", "AMZN", "PLTR", "NVDA", "META", "NFLX", "INTC"]
    with st.spinner("Running multi-stock backtest..."):
        df_multi = run_multi_stock_backtest(tickers, period, smaSmall, smaLarge, stopLoss, takeProfit, fee)

    st.subheader("Multi-Stock results:")
    st.dataframe(df_multi)
    st.write("Average Metrics:")
    
    avg_sharpe = df_multi["sharpe"].mean()
    avg_return = df_multi["return"].mean()
    outperf = (df_multi["excess"] > 0).mean()

    st.write(f"Average Sharpe: {avg_sharpe:.2f}")
    st.write(f"Average Return: {avg_return:.2%}")
    st.write(f"Outperformance Rate: {outperf:.0%}")



fig, ax = plt.subplots()
ax.plot(data["portfolio"], label="Strategy Portfolio")
ax.plot(data["market"], label="Market Portfolio")
ax.set_title(f"{ticker} Strategy vs Market")

ax.legend()
st.pyplot(fig)


st.subheader("S&P500 Analysis")

@st.cache_data
def get_sp500_data():
    df = pd.read_csv("SP500.csv")

    # fix format pour yfinance
    df["Symbol"] = df["Symbol"].apply(lambda x: x.replace(".", "-"))

    return df

mode = st.selectbox("Select Mode", ["Custom Sample", "Full Market (SPY)", "By Sector"], index=0)


if mode == "Custom Sample":
    n_stocks = st.slider("Number of stocks to test", 5, 100, 20)

    if st.button("Run Sample Analysis"):
        df_sp = get_sp500_data()
        tickers = df_sp["Symbol"].tolist()[:n_stocks]

        df_multi = run_multi_stock_backtest(
            tickers,
            period,
            smaSmall,
            smaLarge,
            stopLoss,
            takeProfit,
            fee
        )

        st.dataframe(df_multi)

        avg_sharpe = df_multi["sharpe"].mean()
        avg_return = df_multi["return"].mean()
        avg_market = df_multi["market"].mean()
        outperf = (df_multi["excess"] > 0).mean()

        st.subheader("Summary")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Avg Return", f"{avg_return:.2%}")
        col2.metric("Avg Market", f"{avg_market:.2%}")
        col3.metric("Avg Sharpe", f"{avg_sharpe:.2f}")
        col4.metric("Outperformance", f"{outperf:.0%}")

elif mode == "Full Market (SPY)":
    if st.button("Run SPY Benchmark"):
        spy_data = load_data("SPY", period)

        spy_data = SMA(spy_data, smaSmall, smaLarge)
        spy_data, tradesNull = backtest(spy_data, 10000, stopLoss, takeProfit, fee)
        metrics = calculate_metrics(spy_data)

        col1, col2, col3 = st.columns(3)
        col1.metric("SPY Return", f"{metrics['market_return']:.2%}")
        col2.metric("Strategy Return", f"{metrics['total_return']:.2%}")
        col3.metric("Sharpe", f"{metrics['sharpe_ratio']:.2f}")


elif mode == "By Sector":
    df_sp = get_sp500_data()

    sectors = df_sp["Sector"].unique()
    selected_sector = st.selectbox("Select Sector", sectors)

    n_stocks = st.slider("Number of stocks", 5, 50, 20)

    if st.button("Run Sector Analysis"):
        df_sector = df_sp[df_sp["Sector"] == selected_sector]

        tickers = df_sector["Symbol"].tolist()[:n_stocks]

        df_multi = run_multi_stock_backtest(
            tickers,
            period,
            smaSmall,
            smaLarge,
            stopLoss,
            takeProfit,
            fee
        )

        st.dataframe(df_multi)

        # metrics
        avg_sharpe = df_multi["sharpe"].mean()
        outperf = (df_multi["excess"] > 0).mean()

        col1, col2 = st.columns(2)
        col1.metric("Avg Sharpe", f"{avg_sharpe:.2f}")
        col2.metric("Outperformance", f"{outperf:.0%}")



st.subheader("Returns Distribution")

fig, ax = plt.subplots()
ax.hist(data["strategy_returns"].dropna(), bins=50)
ax.set_title("Strategy returns distribution")
ax.set_xlabel("Returns")
ax.set_ylabel("Frequency")
st.pyplot(fig)


st.subheader("Log scale portfolio value")
fig, ax = plt.subplots()
ax.plot(data["portfolio"], label="Strategy Portfolio")
ax.plot(data["market"], label="Market Portfolio")
ax.set_yscale("log")
ax.set_title(f"{ticker} Strategy vs Market (Log Scale)")
ax.legend()
st.pyplot(fig)


st.subheader("Drawdown")
fig, ax = plt.subplots()
ax.plot(data["drawdown"], label="Drawdown")

ax.set_title(f"{ticker} Drawdown")
ax.set_ylabel("Drawdown (%)")
ax.legend()

st.pyplot(fig)