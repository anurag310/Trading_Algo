import numpy as np
import pandas as pd
from src.indicators import add_indicators
from src.risk import position_size

def test_indicators():
    idx=pd.date_range("2020-01-01",periods=260,freq="B")
    c=pd.Series(np.linspace(100,150,260),index=idx)
    d=pd.DataFrame({"Open":c,"High":c*1.01,"Low":c*.99,"Close":c,"Volume":10000},index=idx)
    out=add_indicators(d)
    assert {"RSI","MACD","SMA50","SMA200","ATR","Relative_Volume"}.issubset(out.columns)

def test_position_limit():
    r=position_size(25000,100,95)
    assert r["position_value"]<=2500
    assert r["cash_risk"]<=250
