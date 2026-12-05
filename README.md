# Market Pulse: a yfinance + Streamlit dashboard

Built by **Satyaki Das**, Classroom Tech · Call / WhatsApp **+91 89818 38547** · [classroomtech.in](https://classroomtech.in)

An interactive market dashboard that pulls live and historical data from Yahoo Finance
through the [`yfinance`](https://pypi.org/project/yfinance/) package and lets you slice it with
a sidebar of filters.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

## Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit UI: sidebar filters and the five tabs |
| `data.py` | All yfinance calls (`download`, `Ticker.info`, `income_stmt`, `dividends`), cached with `st.cache_data` |
| `analytics.py` | Indicators (SMA, EMA, Bollinger, RSI, MACD) and risk/return metrics |
| `branding.py` | Classroom Tech name, contact details, colours and logo paths (edit here to change branding everywhere) |
| `assets/` | Classroom Tech logos (light for dark backgrounds, dark for white) |
| `config.py` | Ticker universe (US, India NSE, indices, ETFs, crypto, commodities/FX), periods, intervals |
| `requirements.txt` | Python dependencies |
| `.streamlit/config.toml` | Theme |
| `docs/capture_screenshots.py` | Takes screenshots of each tab (Playwright + Chrome) |
| `docs/make_pdf.py` | Builds `docs/Market_Pulse_Dashboard.pdf` |

## Filters

1. **Universe**: market, sector, tickers, free-text custom tickers (any Yahoo symbol).
2. **Time**: preset period (1M to 10Y, YTD) or a custom date range; daily / weekly / monthly bars.
3. **Chart**: price field, chart type (candlestick, OHLC, line, area), rebase to 100, log scale, indicators.
4. **Screener**: period-return range, max volatility, min Sharpe, optional "apply to all charts", risk-free rate.

## Tabs

- **Overview**: KPI cards, comparison chart, screener table, period-return bars.
- **Technicals**: price chart with overlays plus Volume / RSI / MACD panels.
- **Risk & Returns**: risk-return scatter, correlation heatmap, drawdowns, return histogram, rolling volatility, monthly heatmap.
- **Fundamentals**: valuation snapshot, metric comparison, annual income statement, dividend history.
- **Data**: raw OHLCV table with CSV downloads.

Data comes from Yahoo Finance's public endpoints and is meant for research and learning, not trading.
