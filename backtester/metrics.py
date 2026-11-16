def calculate_metrics(df):
    # Total return 
    final_value = df["portfolio"].iloc[-1]
    initial_value = df["portfolio"].iloc[0]
    total_return = (final_value - initial_value) / initial_value # percentage change

    # Volatility
    daily_volatility = df["strategy_returns"].std()
    volatility = daily_volatility * (252 ** 0.5) # annualize the volatility

    #sharpe ratio
    mean_return = df["strategy_returns"].mean()
    if daily_volatility != 0:
        sharpe_ratio = (mean_return / daily_volatility) * (252 ** 0.5) # annualize the sharpe ratio
    else:
        sharpe_ratio = 0

    # <0 : bad, about 1 : good, >2 : excellent

    # max drawdown
    df["peak"] = df["portfolio"].cummax()
    df["drawdown"] = (df["portfolio"] - df["peak"]) / df["peak"]
    max_drawdown = df["drawdown"].min() # most negative drawdown



    # market metrics
    market_initial = df["market"].iloc[0]
    market_final = df["market"].iloc[-1]

    market_return = (market_final - market_initial) / market_initial


    # compare
    excess_return = total_return - market_return



    # returns
    return {
        "total_return": total_return,
        "market_return": market_return,
        "excess_return": excess_return,
        "volatility": volatility,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": max_drawdown,
        "trades": df["trades"].iloc[-1]
    }