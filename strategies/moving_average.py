def SMA(df, shortWindow, longWindow):
    df = df.copy()
    
    # MA20
    df[f"MA{shortWindow}"] = df["Close"].rolling(window=shortWindow).mean()
    # MA50
    df[f"MA{longWindow}"] = df["Close"].rolling(window=longWindow).mean()

    # compare 
    df["Signal"] = (df[f"MA{shortWindow}"] > df[f"MA{longWindow}"]).astype(int) # signal is 1 if greater else 0

    return df