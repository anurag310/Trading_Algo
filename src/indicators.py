import numpy as np
import pandas as pd

def add_indicators(df):
    d = df.copy()
    c, h, l, v = d.Close, d.High, d.Low, d.Volume
    for n in [20, 50, 100, 200]: d[f"SMA{n}"] = c.rolling(n).mean()
    d["EMA12"] = c.ewm(span=12, adjust=False).mean()
    d["EMA26"] = c.ewm(span=26, adjust=False).mean()
    d["MACD"] = d.EMA12 - d.EMA26
    d["MACD_Signal"] = d.MACD.ewm(span=9, adjust=False).mean()
    d["MACD_Hist"] = d.MACD - d.MACD_Signal
    delta = c.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    d["RSI"] = (100 - 100/(1 + gain/loss.replace(0, np.nan))).fillna(50)
    prev = c.shift(1)
    tr = pd.concat([h-l, (h-prev).abs(), (l-prev).abs()], axis=1).max(axis=1)
    d["ATR"] = tr.rolling(14).mean()
    d["ATR_Pct"] = d.ATR/c
    d["Volume_SMA20"] = v.rolling(20).mean()
    d["Relative_Volume"] = v/d.Volume_SMA20.replace(0, np.nan)
    d["Return_1D"] = c.pct_change()
    d["Return_5D"] = c.pct_change(5)
    d["Return_20D"] = c.pct_change(20)
    d["Volatility_20D"] = d.Return_1D.rolling(20).std()*np.sqrt(252)
    d["High_20D"], d["Low_20D"] = h.rolling(20).max(), l.rolling(20).min()
    return d

def technical_summary(df):
    r = df.dropna(subset=["Close"]).iloc[-1]
    above50 = pd.notna(r.SMA50) and r.Close > r.SMA50
    above200 = pd.notna(r.SMA200) and r.Close > r.SMA200
    macd = r.MACD > r.MACD_Signal
    trend = "Bullish" if above50 and above200 and macd else "Bearish" if not above50 and not above200 and not macd else "Mixed"
    return {"Trend": trend, "RSI": float(r.RSI), "Momentum": "Overbought" if r.RSI >= 70 else "Oversold" if r.RSI <= 30 else "Neutral",
            "Above SMA50": bool(above50), "Above SMA200": bool(above200), "MACD Bullish": bool(macd),
            "Relative Volume": float(r.Relative_Volume) if pd.notna(r.Relative_Volume) else None,
            "ATR": float(r.ATR) if pd.notna(r.ATR) else None}
