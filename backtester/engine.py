import pandas as pd
def backtest(df, capital, stopLoss, takeProfit, fee=0):
    # variables for stop-loss and take-profit
    in_position = False
    entry_price = 0
    trade = 0
    trades = []
    entryIndex = 0

    portfolio = [capital]
    # return : change in percentage each day
    df["returns"] = df["Close"].pct_change().fillna(0)
    # we need to shift the signal by 1 day to simulate buying at the close of the day
    df["Signal"] = df["Signal"].shift(1)


    for i in range(1, len(df)):
        was_in_position = in_position # to check if we were in position before this iteration
        price = df["Close"].iloc[i]
        if isinstance(price, pd.Series):
            price = price.iloc[0]
        prev_portfolio = portfolio[-1]

        # if not in pos
        if not in_position:
            if df["Signal"].iloc[i] == 1:
                entry_price = price
                entryIndex = df.index[i]
                in_position = True
                prev_portfolio = prev_portfolio * (1 - fee) 
                trade+=1
        
        # if in pos
        else:
            exit_trade = False

            if price < entry_price * (1 - stopLoss):
                exit_trade = True
            elif price > entry_price * (1 + takeProfit):
                exit_trade = True
            elif df["Signal"].iloc[i] == 0:
                exit_trade = True

            if exit_trade:
                exit_price = price
                exit_index = df.index[i]

                trade_return = (exit_price - entry_price) / entry_price

                trades.append({
                    "entry_date": entryIndex,
                    "exit_date": exit_index,
                    "entry_price": entry_price,
                    "exit_price": exit_price,
                    "return": trade_return
                })

                in_position = False
                entry_price = 0
                entryIndex = None

                prev_portfolio = prev_portfolio * (1 - fee)
                trade += 1
        
        if was_in_position:
            ret = df["returns"].iloc[i]
            if pd.isna(ret):
                ret = 0
            new_portfolio = prev_portfolio * (1 + ret)
        else:
            new_portfolio = prev_portfolio
        portfolio.append(new_portfolio)

    
    df = df.copy()
    df["portfolio"] = portfolio
    
    
    # the market line
    df["market"] = (1 + df["returns"]).cumprod() * capital

    df = df.iloc[1:].copy()

    # strategy return : signal * return
    df["strategy_returns"] = df["portfolio"] .pct_change().fillna(0)

    df["trades"] = trade
    
    df["cummax"] = df["portfolio"].cummax()
    df["drawdown"] = (df["portfolio"] - df["cummax"]) / df["cummax"]

    return df, trades