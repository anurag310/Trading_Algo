import math
import pandas as pd
import yfinance as yf

def normalize_symbol(symbol, market):
    s = symbol.strip().upper()
    if not s:
        raise ValueError("Enter a ticker symbol.")
    if market == "India (NSE)" and "." not in s: return s + ".NS"
    if market == "India (BSE)" and "." not in s: return s + ".BO"
    return s

def fetch_history(symbol, market, period="5y"):
    ticker = normalize_symbol(symbol, market)
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False, threads=False)
    if df is None or df.empty:
        raise ValueError(f"No price history for {ticker}; verify symbol/provider availability.")
    if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
    cols = ["Open", "High", "Low", "Close", "Volume"]
    missing = [c for c in cols if c not in df.columns]
    if missing: raise ValueError(f"Missing price columns: {missing}")
    return df[cols].dropna(subset=["Close"])

def _num(x):
    try:
        if x is None: return None
        if hasattr(x, "item"): x = x.item()
        x = float(x)
        return x if math.isfinite(x) else None
    except (ValueError, TypeError): return None

def fetch_fundamentals(symbol, market):
    ticker = normalize_symbol(symbol, market)
    t = yf.Ticker(ticker)
    try:
        info = t.get_info()
        error = None
    except Exception as e:
        info, error = {}, str(e)
    roce = _num(info.get("returnOnCapitalEmployed"))
    try:
        inc, bal = t.financials, t.balance_sheet
        ebitrow = next((x for x in ["EBIT", "Operating Income"] if x in inc.index), None)
        assetsrow = "Total Assets" if "Total Assets" in bal.index else None
        liabrow = next((x for x in ["Current Liabilities", "Total Current Liabilities"] if x in bal.index), None)
        if roce is None and ebitrow and assetsrow:
            ebit, assets = _num(inc.loc[ebitrow].iloc[0]), _num(bal.loc[assetsrow].iloc[0])
            liab = _num(bal.loc[liabrow].iloc[0]) if liabrow else 0
            employed = (assets or 0) - (liab or 0)
            if ebit is not None and employed > 0: roce = ebit / employed
    except Exception:
        pass
    return {
        "Company": info.get("longName") or info.get("shortName") or ticker,
        "Sector": info.get("sector"), "Industry": info.get("industry"),
        "Currency": info.get("currency"), "Market Cap": _num(info.get("marketCap")),
        "Trailing P/E": _num(info.get("trailingPE")), "Forward P/E": _num(info.get("forwardPE")),
        "Price / Book": _num(info.get("priceToBook")), "ROE": _num(info.get("returnOnEquity")),
        "ROCE (estimated)": roce, "EPS": _num(info.get("trailingEps")),
        "Revenue Growth": _num(info.get("revenueGrowth")), "Earnings Growth": _num(info.get("earningsGrowth")),
        "Debt / Equity": _num(info.get("debtToEquity")), "Profit Margin": _num(info.get("profitMargins")),
        "Operating Cash Flow": _num(info.get("operatingCashflow")), "Free Cash Flow": _num(info.get("freeCashflow")),
        "Dividend Yield": _num(info.get("dividendYield")), "52 Week High": _num(info.get("fiftyTwoWeekHigh")),
        "52 Week Low": _num(info.get("fiftyTwoWeekLow")), "Provider": "Yahoo Finance via yfinance",
        "Provider Error": error,
        "Data caveat": "Fields may be missing, delayed, inconsistently defined or unavailable."
    }


def usd_inr_rate():
    # Yahoo Finance USDINR=X quote is INR per USD.
    fx = yf.download("USDINR=X", period="5d", auto_adjust=True, progress=False, threads=False)
    if fx is None or fx.empty:
        raise RuntimeError("Unable to retrieve USD/INR rate; cannot safely convert the INR simulation budget.")
    close = fx["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    rate = float(close.dropna().iloc[-1])
    if rate <= 0:
        raise RuntimeError("Invalid USD/INR quote.")
    return rate
