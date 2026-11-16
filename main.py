import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd
from strategies.moving_average import SMA
from backtester.engine import backtest


#fetch data
symbol = "AAPL"
period = "1y"
data = yf.download(symbol, period=period)
# flatten columns if multi-index
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

#apply the SMA strategy
data = SMA(data, 20, 50)

#backest the strategy
capital = 10000
stopLoss = 0.05 # 10% stop loss
takeProfit = 0.1 # 10% take profit
data, trades = backtest(data, capital, stopLoss, takeProfit)

# ploting
plt.plot(data["portfolio"], label="Strategy Portfolio")
plt.plot(data["market"], label="Market Portfolio")
plt.legend()
plt.show()

# metrics
from backtester.metrics import calculate_metrics
metrics = calculate_metrics(data)


print(metrics)
