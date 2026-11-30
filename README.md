# AI Stock Intelligence — India + US

Python research dashboard for fundamentals, technical indicators, a machine-learning baseline, backtesting and risk sizing. **Analysis-only: no broker order execution is included.**

## Install (Windows PowerShell)

```powershell
cd ai_stock_intelligence
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install streamlit pandas numpy yfinance plotly scikit-learn requests python-dotenv matplotlib seaborn ta scipy beautifulsoup4 sqlalchemy
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux: create a venv with `python3 -m venv .venv`, activate with `source .venv/bin/activate`, then install and run the same commands.

Open the localhost URL printed by Streamlit (usually http://localhost:8501).

## Ticker formats

- NSE: `RELIANCE`, `TCS`, `INFY` (automatically appends `.NS`)
- BSE: `RELIANCE.BO`
- US: `AAPL`, `MSFT`, `NVDA`

The starter uses Yahoo Finance through `yfinance`. Data may be delayed, incomplete, rate-limited, or missing. This is not an exchange-certified or guaranteed real-time feed. For production, replace `src/data.py` with a licensed provider and verify all fields against official company filings.

## Included

- Fundamentals: P/E, P/B, ROE, estimated ROCE, EPS, revenue/earnings growth, debt/equity, profit margin, operating cash flow and free cash flow.
- Technicals: SMA 20/50/100/200, EMA 12/26, MACD, RSI, ATR, relative volume, returns and volatility.
- ML: Random Forest predicts whether close may be higher after five sessions. Uses a chronological 80/20 holdout and reports accuracy, precision, recall and ROC AUC when possible.
- Backtest: long-only trend rules for long-term and swing modes, next-session signal application, configurable simple fees/slippage, CAGR approximation, drawdown and Sharpe approximation.
- Risk: position sizing from a 1% risk budget and 10% maximum position allocation by default.
- Dashboard: charts, fundamental/technical tabs, ML metrics, backtest and CSV download.

## Currency note

The simulation capital defaults to 25,000 and is interpreted in the account currency used for that ticker's data. For Indian stocks, the default ₹25,000 is used as INR. For US stocks, the app fetches the current USD/INR quote and converts the same INR budget into USD for the backtest. The exchange rate is shown in the Backtest & risk tab. FX quote availability is required for US simulations.

## Test

```bash
pytest -q
```

## Project structure

```text
ai_stock_intelligence/
├── app.py
├── config.yaml
├── requirements.txt
├── README.md
├── .env.example
├── src/
│   ├── config.py
│   ├── data.py
│   ├── indicators.py
│   ├── fundamentals.py
│   ├── signals.py
│   ├── ml.py
│   ├── backtest.py
│   ├── risk.py
│   └── universe.py
└── tests/
    └── test_indicators.py
```

## Validation checklist before using real capital

1. Verify financial data and ratios against official filings.
2. Use a point-in-time, survivorship-bias-aware stock universe.
3. Add walk-forward tests: train on past data and test on later unseen windows.
4. Model corporate actions, dividends, delistings, taxes, spreads, slippage, liquidity and market impact.
5. Compare with buy-and-hold and a relevant index benchmark.
6. Track net returns, max drawdown, Sharpe/Sortino, profit factor, turnover and exposure.
7. Paper trade across different market regimes before considering any real trading.

A high win rate alone is not enough. Focus on robust risk-adjusted returns after costs. The model's probability is uncalibrated and is not a guaranteed probability of profit.

## Important

Educational research software, not personalized financial advice. It does not promise 85% accuracy or any investment return. No live orders are placed. Check current broker, exchange, regulatory, tax and market-data licensing requirements before any future automation.
