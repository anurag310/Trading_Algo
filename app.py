import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.config import CONFIG
from src.data import fetch_history,fetch_fundamentals,normalize_symbol,usd_inr_rate
from src.indicators import add_indicators,technical_summary
from src.fundamentals import fundamental_score,valuation_note
from src.signals import score_signal
from src.ml import train_and_predict
from src.backtest import run_backtest
from src.risk import position_size
from src.universe import INDIA_WATCHLIST,US_WATCHLIST

st.set_page_config(page_title="AI Stock Intelligence",page_icon="📈",layout="wide")
st.title("📈 AI Stock Intelligence")
st.caption("India + US | Long-term + Swing | Research and analysis only")
with st.sidebar:
    st.header("Settings")
    market=st.selectbox("Market",["India (NSE)","India (BSE)","US"])
    strategy=st.selectbox("Strategy",["Long-term","Swing"])
    period=st.selectbox("History",["2y","5y","10y"],index=1)
    defaults=INDIA_WATCHLIST if market.startswith("India") else US_WATCHLIST
    symbol=st.text_input("Ticker",defaults[0])
    capital=st.number_input("Simulation capital (account currency)",min_value=1000,value=25000,step=1000)
    run=st.button("Analyse stock",type="primary",use_container_width=True)
st.info("Yahoo Finance/yfinance data can be delayed, incomplete or unavailable. This application does not place orders.")
if run:
    try:
        ticker=normalize_symbol(symbol,market)
        with st.spinner(f"Fetching {ticker}..."):
            raw=fetch_history(symbol,market,period)
            df=add_indicators(raw)
            f=fetch_fundamentals(symbol,market)
            fs,fd=fundamental_score(f)
            tech=technical_summary(df)
            sig=score_signal(df,fs,strategy)
            ml=train_and_predict(df,int(CONFIG["app"]["prediction_horizon_days"]),int(CONFIG["app"]["minimum_training_rows"]))
            fx_note = None
            backtest_capital = float(capital)
            if market == "US":
                fx = usd_inr_rate()
                backtest_capital = float(capital) / fx
                fx_note = {"USD/INR": fx, "INR budget": float(capital), "US simulation budget (USD)": backtest_capital}
            bt,bm=run_backtest(df,strategy,backtest_capital,CONFIG["app"]["brokerage_bps"],CONFIG["app"]["slippage_bps"])
        st.subheader(f"{f.get('Company') or ticker} · {ticker}")
        a,b,c,d=st.columns(4)
        a.metric("Latest close",f"{df.Close.iloc[-1]:,.2f} {f.get('Currency') or ''}")
        b.metric("Fundamental score","N/A" if fs is None else f"{fs}/100")
        c.metric("Trend",tech["Trend"])
        d.metric("Rule signal",sig["Signal"])
        t1,t2,t3,t4,t5=st.tabs(["Overview","Fundamentals","Technicals","ML","Backtest & risk"])
        with t1:
            fig=go.Figure(go.Candlestick(x=df.index,open=df.Open,high=df.High,low=df.Low,close=df.Close,name="Price"))
            for col in ["SMA20","SMA50","SMA200"]: fig.add_trace(go.Scatter(x=df.index,y=df[col],name=col))
            fig.update_layout(height=520,xaxis_rangeslider_visible=False)
            st.plotly_chart(fig,use_container_width=True)
            st.write({"Signal":sig["Signal"],"Score":sig["Rule Score"],"Reasons":sig["Reasons"]})
        with t2:
            st.dataframe(pd.DataFrame(f.items(),columns=["Metric","Value"]),use_container_width=True,hide_index=True)
            st.write({"Fundamental score":fs,"Checks":fd})
            st.info(valuation_note(f))
        with t3:
            st.write(tech)
            st.line_chart(df[["RSI"]])
            st.line_chart(df[["Volume","Volume_SMA20"]].tail(120))
        with t4:
            if ml["status"]!="ok": st.warning(ml["message"])
            else:
                st.metric("Model probability score: up",f"{ml['probability_up']:.1%}")
                st.write(ml["metrics"])
                st.warning(ml["note"])
        with t5:
            x,y,z,w=st.columns(4)
            x.metric("Total return",f"{bm['Total return']:.1%}")
            y.metric("CAGR approx.",f"{bm['CAGR (approx.)']:.1%}")
            z.metric("Max drawdown",f"{bm['Max drawdown']:.1%}")
            w.metric("Sharpe approx.","N/A" if bm["Sharpe (approx.)"] is None else f"{bm['Sharpe (approx.)']:.2f}")
            st.line_chart(bt["Equity"])
            st.write(bm)
            if fx_note:
                st.caption(f"US simulation capital converted from INR using current USD/INR quote: {fx_note}")
            atr=tech["ATR"]
            if atr:
                mult=st.slider("Stop distance in ATR",1.0,4.0,2.0,.25)
                entry=float(df.Close.iloc[-1]); stop=entry-mult*atr
                st.write({"Entry":entry,"Illustrative stop":stop,**position_size(backtest_capital,entry,stop)})
        st.download_button("Download analysis CSV",df.to_csv().encode(),f"{ticker.replace('.','_')}_analysis.csv","text/csv")
    except Exception as e:
        st.error(f"Analysis failed: {e}")
        st.caption("Verify symbol, exchange suffix, network connection and provider availability.")
else:
    st.subheader("Try a ticker")
    st.code("NSE: RELIANCE, TCS, INFY\\nBSE: RELIANCE.BO\\nUS: AAPL, MSFT, NVDA")
    st.markdown("Includes fundamental ratios, technical indicators, Random Forest baseline, historical simulation, risk sizing and CSV export.")
    st.warning("No return or accuracy is guaranteed. Validate data and strategy robustness before investing.")
