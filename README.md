# Algorithmic Trading Backtesting App

A Python-based backtesting platform to evaluate trading strategies on historical market data.  
Built with a focus on clean architecture, performance, and realistic trading assumptions.



## Features

- Backtesting engine with:
  - Stop-loss & take-profit
  - Trading fees simulation
  - Portfolio tracking

- Strategy:
  - Moving Average Crossover (SMA)

- Analysis tools:
  - Sharpe ratio, volatility, drawdown
  - Trade-level logging (entry/exit, returns)
  - Return distribution visualization
  - Drawdown charts

- Optimization:
  - Grid search over parameters (SMA, SL, TP)

- Multi-asset testing:
  - Test strategy across multiple stocks
  - S&P 500 sampling
  - Sector-based analysis
  - Benchmark vs SPY

- Interactive UI:
  - Built with Streamlit



## Strategy Overview

The core strategy is a **Simple Moving Average crossover**:

- Buy when short-term SMA crosses above long-term SMA
- Exit based on:
  - Signal reversal
  - Stop-loss
  - Take-profit


## Important Considerations

This project includes realistic trading assumptions:

- Signal shift to avoid look-ahead bias  
- Trading fees impact performance  
- Survivorship bias (current S&P500 constituents used)




## Example Insights

- Raw backtests without fees can be misleading  
- Small per-trade edges (~0.2%) disappear with realistic costs  
- Strategy performance varies significantly across assets  



## Project Structure

Algo Trading
├─ README.md
├─ SP500.csv
├─ app
│  └─ app.py
├─ backtester
│  ├─ engine.py
│  ├─ grid_search.py
│  ├─ metrics.py
│  └─ multi_stock.py
├─ main.py
└─ strategies
   └─ moving_average.py



## Installation
pip install -r requirements.txt

or manually :
pip install pandas numpy matplotlib yfinance streamlit




## Run the App
streamlit run app/app.py



## Future improvements
Additional strategies
More realistic exectution modeling
More realistic fees



## Licence
MIT Licence


## Author
Student at McGill in mathematics and computer science