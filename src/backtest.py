import numpy as np

def run_backtest(df, strategy="Swing", initial_capital=25000, fee_bps=10, slippage_bps=5):
    d = df.copy().dropna(subset=["Close"])
    if strategy == "Long-term":
        entries = (d.Close > d.SMA200) & (d.SMA50 > d.SMA200)
        exits = d.Close < d.SMA200
    else:
        entries = (d.Close > d.SMA50) & (d.MACD > d.MACD_Signal) & (d.RSI < 70)
        exits = (d.Close < d.SMA20) | (d.RSI > 78)
    state, pos = 0, []
    for ix in d.index:
        if state == 0 and bool(entries.loc[ix]): state = 1
        elif state == 1 and bool(exits.loc[ix]): state = 0
        pos.append(state)
    d["Position"] = __import__("pandas").Series(pos,index=d.index).shift(1).fillna(0)
    ret = d.Close.pct_change().fillna(0)
    turnover = d.Position.diff().abs().fillna(d.Position.abs())
    costs = turnover*((fee_bps+slippage_bps)/10000)
    d["Strategy Return"] = d.Position*ret-costs
    d["Equity"] = initial_capital*(1+d["Strategy Return"]).cumprod()
    d["Drawdown"] = d.Equity/d.Equity.cummax()-1
    years = max(len(d)/252,1/252)
    std = d["Strategy Return"].std()
    final = float(d.Equity.iloc[-1])
    metrics = {"Initial capital":float(initial_capital),"Final equity":final,
        "Total return":float(final/initial_capital-1),
        "CAGR (approx.)":float((final/initial_capital)**(1/years)-1) if final>0 else -1,
        "Max drawdown":float(d.Drawdown.min()),
        "Sharpe (approx.)":float(d["Strategy Return"].mean()/std*np.sqrt(252)) if std and np.isfinite(std) else None,
        "Exposure":float(d.Position.mean()),"Position changes":int((turnover>0).sum()),
        "Note":"Simplified daily long-only simulation; no taxes, market impact, dividends, delistings, intraday stops or partial fills."}
    return d, metrics
