"""
Market Pulse by Classroom Tech (Satyaki Das, +91 89818 38547) - a multi-filter stock / crypto / index dashboard built on yfinance.

Run:  streamlit run app.py
"""

from datetime import date, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import analytics as an
from config import (INDICATORS, INTERVALS, MARKETS, PERIODS, PERIODS_PER_YEAR,
                    UNIVERSE)
from branding import BLUE, BRAND, DARK, DARKER, LOGO_DARK, LOGO_LIGHT, ORANGE, logo_b64
from data import load_dividends, load_financials, load_info, load_many_info, load_prices

st.set_page_config(page_title="Market Pulse | Classroom Tech", page_icon="📈", layout="wide",
                   menu_items={"About": f"Market Pulse by {BRAND['author']}, {BRAND['org']}. Call / WhatsApp {BRAND['phone']}"})
st.logo(LOGO_DARK, link=BRAND["site_url"], size="large")

PALETTE = [BLUE, "#f97316", "#16a34a", "#db2777", "#7c3aed",
           "#0891b2", "#ca8a04", "#dc2626", "#4b5563", "#65a30d"]
UP, DOWN = "#16a34a", "#dc2626"
PLOTLY_CFG = {"displaylogo": False}

st.markdown(
    """
    <style>
      div[data-testid="stMetric"] {background: rgba(127,127,127,.06);
        border: 1px solid rgba(127,127,127,.18); border-radius: 10px; padding: 10px 14px;}
      .block-container {padding-top: 3.2rem;}
      .ct-hero {background: linear-gradient(120deg, %(darker)s 0%%, %(dark)s 70%%, #10233f 100%%);
        border-radius: 14px; padding: 22px 26px; display: flex; align-items: center;
        justify-content: space-between; gap: 18px; flex-wrap: wrap; margin-bottom: 6px;}
      .ct-hero img {height: 30px; display: block;}
      .ct-kicker {color: %(orange)s; font-size: .72rem; font-weight: 700; letter-spacing: .14em;
        text-transform: uppercase; margin: 12px 0 2px;}
      .ct-title {color: #fff !important; font-size: 2.1rem; font-weight: 800; line-height: 1.15; margin: 0;}
      .ct-by {color: #aab2bf; font-size: .92rem; margin-top: 4px;}
      .ct-by b {color: #fff;}
      .ct-cta {display: flex; flex-direction: column; gap: 8px; align-items: flex-end;}
      .ct-btn {background: %(blue)s; color: #fff !important; text-decoration: none !important;
        padding: 10px 16px; border-radius: 9px; font-weight: 700; font-size: .95rem; white-space: nowrap;}
      .ct-links a {color: #aab2bf !important; font-size: .82rem; margin-left: 12px; text-decoration: none;}
      .ct-card {border: 1px solid rgba(127,127,127,.25); border-radius: 10px; padding: 12px 14px;
        font-size: .85rem; line-height: 1.55;}
      .ct-card a {color: %(blue)s; text-decoration: none; font-weight: 600;}
      .ct-foot {margin-top: 28px; padding: 14px 4px; border-top: 1px solid rgba(127,127,127,.25);
        color: #6b7280; font-size: .85rem; text-align: center;}
      .ct-foot a {color: %(blue)s; text-decoration: none; font-weight: 600;}
    </style>
    """ % {"darker": DARKER, "dark": DARK, "blue": BLUE, "orange": ORANGE},
    unsafe_allow_html=True,
)


def label(t: str) -> str:
    return f"{t} · {UNIVERSE[t][0]}" if t in UNIVERSE else t


# =====================================================================
# Sidebar filters
# =====================================================================
sb = st.sidebar
sb.title("📈 Market Pulse")
sb.caption(f"By **{BRAND['author']}** · {BRAND['org']}  \nData: Yahoo Finance via `yfinance`")

sb.subheader("1. Universe")
markets = sb.multiselect("Market", MARKETS, default=["US Equities", "Indices"])
sector_opts = sorted({v[2] for v in UNIVERSE.values() if v[1] in markets})
sectors = sb.multiselect("Sector", sector_opts, default=sector_opts)

ticker_opts = [t for t, v in UNIVERSE.items() if v[1] in markets and v[2] in sectors]
default_tickers = [t for t in ["AAPL", "MSFT", "NVDA", "^GSPC"] if t in ticker_opts] or ticker_opts[:4]
picked = sb.multiselect("Tickers", ticker_opts, default=default_tickers, format_func=label)

custom = sb.text_input("Add custom tickers (comma separated)", placeholder="e.g. NFLX, WIPRO.NS, DOGE-USD")
custom_list = [c.strip().upper() for c in custom.split(",") if c.strip()]
tickers = list(dict.fromkeys(picked + custom_list))  # keep order, drop duplicates

sb.subheader("2. Time")
range_mode = sb.radio("Range", ["Preset", "Custom"], horizontal=True)
today = date.today()
if range_mode == "Preset":
    preset = sb.select_slider("Period", options=list(PERIODS), value="1Y")
    start = date(today.year, 1, 1) if preset == "YTD" else today - timedelta(days=PERIODS[preset])
    end = today
else:
    start, end = sb.date_input("Start / End", value=(today - timedelta(days=365), today),
                               max_value=today)
interval_name = sb.selectbox("Interval", list(INTERVALS), index=0)
interval = INTERVALS[interval_name]

sb.subheader("3. Chart")
price_field = sb.selectbox("Price field", ["Close", "Open", "High", "Low"])
chart_type = sb.radio("Chart type (Technicals tab)", ["Candlestick", "OHLC", "Line", "Area"], horizontal=True)
normalize = sb.toggle("Rebase prices to 100", value=True)
log_scale = sb.toggle("Log scale", value=False)
indicators = sb.multiselect("Indicators", INDICATORS, default=["SMA 20", "SMA 50", "Volume", "RSI (14)"])

sb.subheader("4. Screener")
ret_range = sb.slider("Period return % between", -100, 500, (-100, 500), step=5)
max_vol = sb.slider("Max annualised volatility %", 5, 200, 200, step=5)
min_sharpe = sb.slider("Min Sharpe ratio", -3.0, 5.0, -3.0, step=0.1)
apply_screen = sb.checkbox("Apply screener to all charts", value=False)
rf = sb.number_input("Risk-free rate % (for Sharpe)", 0.0, 15.0, 4.0, step=0.25) / 100

if sb.button("🔄 Clear cache & refresh"):
    st.cache_data.clear()

sb.markdown(
    f"""<div class="ct-card"><b>{BRAND['org']}</b><br>
    Built by {BRAND['author']}<br>
    📞 <a href="{BRAND['tel']}">{BRAND['phone']}</a><br>
    💬 <a href="{BRAND['whatsapp']}" target="_blank">WhatsApp</a> ·
    🌐 <a href="{BRAND['site_url']}" target="_blank">{BRAND['site']}</a><br>
    📸 <a href="{BRAND['instagram_url']}" target="_blank">{BRAND['instagram']}</a></div>""",
    unsafe_allow_html=True,
)

# =====================================================================
# Data
# =====================================================================
st.markdown(
    f"""<div class="ct-hero">
      <div>
        <img src="data:image/png;base64,{logo_b64(LOGO_LIGHT)}" alt="{BRAND['org']}">
        <div class="ct-kicker">Live market analytics</div>
        <div class="ct-title">Market Pulse Dashboard</div>
        <div class="ct-by">Built by <b>{BRAND['author']}</b> · {BRAND['role']}</div>
      </div>
      <div class="ct-cta">
        <a class="ct-btn" href="{BRAND['whatsapp']}" target="_blank">📞 Call / WhatsApp {BRAND['phone']}</a>
        <div class="ct-links"><a href="{BRAND['site_url']}" target="_blank">{BRAND['site']}</a>
          <a href="{BRAND['instagram_url']}" target="_blank">{BRAND['instagram']}</a></div>
      </div>
    </div>""",
    unsafe_allow_html=True,
)

if not tickers:
    st.info("Pick at least one ticker in the sidebar to begin.")
    st.stop()
if start >= end:
    st.error("Start date must be before end date.")
    st.stop()

with st.spinner(f"Downloading {len(tickers)} tickers from Yahoo Finance..."):
    data = load_prices(tuple(tickers), start, end, interval)

if not data or "Close" not in data or data["Close"].empty:
    st.error("No data returned. Check the ticker symbols or widen the date range.")
    st.stop()

missing = [t for t in tickers if t not in data["Close"].columns]
if missing:
    st.warning(f"No data for: {', '.join(missing)}")

prices = data[price_field].dropna(how="all")
ppy = PERIODS_PER_YEAR[interval]
summary = an.summary_table(data["Close"], ppy, rf)

screen_mask = (
    summary["Period Return %"].between(*ret_range)
    & (summary["Volatility %"] <= max_vol)
    & (summary["Sharpe"].fillna(-99) >= min_sharpe)
)
passed = summary.index[screen_mask].tolist()
active = passed if apply_screen else list(summary.index)
if not active:
    st.warning("No tickers pass the screener. Relax the filters in section 4.")
    st.stop()
prices = prices[[t for t in active if t in prices.columns]]
color_map = {t: PALETTE[i % len(PALETTE)] for i, t in enumerate(summary.index)}

st.caption(
    f"{len(active)} tickers · {start:%d %b %Y} → {end:%d %b %Y} · {interval_name} bars · "
    f"{len(prices):,} rows · screener pass: {len(passed)}/{len(summary)}"
)

tab_over, tab_tech, tab_risk, tab_fund, tab_data = st.tabs(
    ["Overview", "Technicals", "Risk & Returns", "Fundamentals", "Data"]
)

# =====================================================================
# Overview
# =====================================================================
with tab_over:
    cols = st.columns(min(len(active), 6))
    for col, t in zip(cols, active[:6]):
        row = summary.loc[t]
        col.metric(label(t)[:28], f"{row['Last Price']:,.2f}",
                   f"{row['Period Return %']:+.1f}% over period",
                   help=f"Last bar change: {row['Change %']:+.2f}%")

    plot_df = an.normalize(prices) if normalize else prices
    fig = go.Figure()
    for t in plot_df.columns:
        fig.add_trace(go.Scatter(x=plot_df.index, y=plot_df[t], name=label(t),
                                 line=dict(color=color_map[t], width=2)))
    fig.update_layout(
        title=f"{price_field} price{' (rebased to 100)' if normalize else ''}",
        height=460, hovermode="x unified", legend=dict(orientation="h", y=-0.15),
        margin=dict(l=10, r=10, t=50, b=10),
        yaxis_type="log" if log_scale else "linear",
    )
    st.plotly_chart(fig, config=PLOTLY_CFG)

    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Screener")
        view = summary.copy()
        view.insert(0, "Name", [UNIVERSE.get(t, (t,))[0] for t in view.index])
        view.insert(1, "Pass", ["✅" if t in passed else "—" for t in view.index])
        st.dataframe(
            view.style.format({c: "{:,.2f}" for c in view.columns if view[c].dtype != object}, na_rep="–")
            .background_gradient(subset=["Period Return %"], cmap="RdYlGn"),
            width="stretch",
        )
    with c2:
        st.subheader("Period return")
        bar = summary.loc[active, "Period Return %"].sort_values()
        fig = go.Figure(go.Bar(x=bar.values, y=[label(t) for t in bar.index], orientation="h",
                               marker_color=[UP if v >= 0 else DOWN for v in bar.values],
                               text=[f"{v:+.1f}%" for v in bar.values], textposition="outside",
                               cliponaxis=False))
        pad = max(abs(bar.min()), abs(bar.max()), 1) * 1.35
        fig.update_layout(height=max(220, 60 * len(bar)), margin=dict(l=10, r=40, t=10, b=10),
                          xaxis=dict(title="%", range=[min(bar.min() * 1.35, 0) or -pad * .1,
                                                       max(bar.max() * 1.35, 0) or pad * .1]))
        st.plotly_chart(fig, config=PLOTLY_CFG)

# =====================================================================
# Technicals
# =====================================================================
with tab_tech:
    focus = st.selectbox("Ticker", active, format_func=label, key="tech_ticker")
    o, h, l, c = (data[f][focus].dropna() for f in ["Open", "High", "Low", "Close"])
    v = data["Volume"][focus].dropna() if "Volume" in data else pd.Series(dtype=float)
    px_series = data[price_field][focus].dropna()

    lower_panels = [i for i in ["Volume", "RSI (14)", "MACD"] if i in indicators]
    rows = 1 + len(lower_panels)
    heights = [0.55] + [0.45 / len(lower_panels)] * len(lower_panels) if lower_panels else [1]
    fig = make_subplots(rows=rows, cols=1, shared_xaxes=True, vertical_spacing=0.03,
                        row_heights=heights, subplot_titles=[label(focus)] + lower_panels)

    if chart_type == "Candlestick":
        fig.add_trace(go.Candlestick(x=c.index, open=o, high=h, low=l, close=c, name="Price",
                                     increasing_line_color=UP, decreasing_line_color=DOWN), 1, 1)
    elif chart_type == "OHLC":
        fig.add_trace(go.Ohlc(x=c.index, open=o, high=h, low=l, close=c, name="Price",
                              increasing_line_color=UP, decreasing_line_color=DOWN), 1, 1)
    else:
        fig.add_trace(go.Scatter(x=px_series.index, y=px_series, name=price_field,
                                 line=dict(color=PALETTE[0], width=2),
                                 fill="tozeroy" if chart_type == "Area" else None), 1, 1)

    overlays = {"SMA 20": (an.sma(c, 20), "#f97316"), "SMA 50": (an.sma(c, 50), "#7c3aed"),
                "SMA 200": (an.sma(c, 200), "#0891b2"), "EMA 20": (an.ema(c, 20), "#db2777")}
    for name, (series, colr) in overlays.items():
        if name in indicators:
            fig.add_trace(go.Scatter(x=series.index, y=series, name=name,
                                     line=dict(color=colr, width=1.4)), 1, 1)
    if "Bollinger Bands" in indicators:
        up, mid, lo = an.bollinger(c)
        fig.add_trace(go.Scatter(x=up.index, y=up, name="BB upper", line=dict(color="#9ca3af", width=1)), 1, 1)
        fig.add_trace(go.Scatter(x=lo.index, y=lo, name="BB lower", line=dict(color="#9ca3af", width=1),
                                 fill="tonexty", fillcolor="rgba(156,163,175,.12)"), 1, 1)

    for i, panel in enumerate(lower_panels, start=2):
        if panel == "Volume":
            colors = np.where(c.reindex(v.index).diff().fillna(0) >= 0, UP, DOWN)
            fig.add_trace(go.Bar(x=v.index, y=v, name="Volume", marker_color=colors, opacity=.6), i, 1)
        elif panel == "RSI (14)":
            r = an.rsi(c)
            fig.add_trace(go.Scatter(x=r.index, y=r, name="RSI", line=dict(color="#7c3aed")), i, 1)
            for lvl in (30, 70):
                fig.add_hline(y=lvl, line_dash="dot", line_color="#9ca3af", row=i, col=1)
        elif panel == "MACD":
            line, sig, hist = an.macd(c)
            fig.add_trace(go.Bar(x=hist.index, y=hist, name="MACD hist",
                                 marker_color=np.where(hist >= 0, UP, DOWN), opacity=.5), i, 1)
            fig.add_trace(go.Scatter(x=line.index, y=line, name="MACD", line=dict(color=PALETTE[0])), i, 1)
            fig.add_trace(go.Scatter(x=sig.index, y=sig, name="Signal", line=dict(color="#f97316")), i, 1)

    fig.update_layout(height=320 + 180 * len(lower_panels), xaxis_rangeslider_visible=False,
                      hovermode="x unified", legend=dict(orientation="h", y=1.04),
                      margin=dict(l=10, r=10, t=60, b=10))
    if log_scale:
        fig.update_yaxes(type="log", row=1, col=1)
    st.plotly_chart(fig, config=PLOTLY_CFG)

    r = summary.loc[focus]
    m = st.columns(5)
    m[0].metric("Last", f"{r['Last Price']:,.2f}", f"{r['Change %']:+.2f}%")
    m[1].metric("Period high", f"{r['Period High']:,.2f}")
    m[2].metric("Period low", f"{r['Period Low']:,.2f}")
    last_rsi = an.rsi(c).dropna()
    m[3].metric("RSI (14)", f"{last_rsi.iloc[-1]:.1f}" if len(last_rsi) else "n/a")
    m[4].metric("Max drawdown", f"{r['Max Drawdown %']:.1f}%")

# =====================================================================
# Risk & returns
# =====================================================================
with tab_risk:
    rets = an.returns(data["Close"][active])
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Risk vs return")
        s = summary.loc[active].reset_index()
        s["Annual Return %"] = rets.mean().values * ppy * 100
        fig = px.scatter(s, x="Volatility %", y="Annual Return %", text="Ticker", color="Ticker",
                         size=np.clip(s["Sharpe"].fillna(0) + 3, 0.5, None),
                         color_discrete_map=color_map, hover_data=["Sharpe", "Max Drawdown %"])
        fig.update_traces(textposition="top center")
        fig.update_layout(height=420, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, config=PLOTLY_CFG)
    with c2:
        st.subheader("Correlation of returns")
        if len(active) > 1:
            corr = rets.corr()
            fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
            fig.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig, config=PLOTLY_CFG)
        else:
            st.info("Select two or more tickers to see correlations.")

    st.subheader("Drawdown from running peak")
    dd = an.drawdown(data["Close"][active]) * 100
    fig = go.Figure()
    for t in dd.columns:
        fig.add_trace(go.Scatter(x=dd.index, y=dd[t], name=label(t), line=dict(color=color_map[t]),
                                 fill="tozeroy", opacity=.5))
    fig.update_layout(height=340, yaxis_title="%", hovermode="x unified",
                      margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, config=PLOTLY_CFG)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Return distribution")
        long = (rets * 100).melt(var_name="Ticker", value_name="Return %").dropna()
        fig = px.histogram(long, x="Return %", color="Ticker", nbins=60, barmode="overlay",
                           opacity=.55, color_discrete_map=color_map)
        fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, config=PLOTLY_CFG)
    with c2:
        win = st.slider("Rolling volatility window (bars)", 5, 120, 30)
        st.subheader("Rolling annualised volatility")
        rv = rets.rolling(win).std() * np.sqrt(ppy) * 100
        fig = go.Figure([go.Scatter(x=rv.index, y=rv[t], name=t, line=dict(color=color_map[t]))
                         for t in rv.columns])
        fig.update_layout(height=300, yaxis_title="%", margin=dict(l=10, r=10, t=10, b=10),
                          hovermode="x unified")
        st.plotly_chart(fig, config=PLOTLY_CFG)

    st.subheader("Monthly returns heatmap")
    hm_t = st.selectbox("Ticker", active, format_func=label, key="hm_ticker")
    monthly = data["Close"][hm_t].dropna().resample("ME").last().pct_change().dropna() * 100
    if len(monthly):
        tbl = monthly.to_frame("r").assign(Year=monthly.index.year, Month=monthly.index.strftime("%b"))
        pivot = tbl.pivot(index="Year", columns="Month", values="r")
        order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        pivot = pivot[[m for m in order if m in pivot.columns]]
        fig = px.imshow(pivot, text_auto=".1f", color_continuous_scale="RdYlGn",
                        color_continuous_midpoint=0, aspect="auto")
        fig.update_layout(height=120 + 40 * len(pivot), margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, config=PLOTLY_CFG)

# =====================================================================
# Fundamentals
# =====================================================================
with tab_fund:
    st.caption("Snapshot from `Ticker.info`. Indices, crypto and FX have few or no fundamentals.")
    with st.spinner("Fetching company profiles..."):
        info = load_many_info(active)
    if info.empty:
        st.info("No fundamentals available for the selected tickers.")
    else:
        fmt = info.set_index("Ticker").copy()
        for col in ["Dividend Yield", "Profit Margin", "ROE", "Beta", "P/E (TTM)", "Forward P/E", "Price / Book"]:
            if col in fmt:
                fmt[col] = pd.to_numeric(fmt[col], errors="coerce")
        if "Market Cap" in fmt:
            fmt["Market Cap"] = pd.to_numeric(fmt["Market Cap"], errors="coerce") / 1e9
            fmt = fmt.rename(columns={"Market Cap": "Market Cap (bn)"})
        if "Dividend Yield" in fmt:
            fmt = fmt.rename(columns={"Dividend Yield": "Dividend Yield %"})
        obj = fmt.select_dtypes(exclude="number").columns
        fmt[obj] = fmt[obj].fillna("–")
        st.dataframe(fmt.style.format(precision=2, na_rep="–"), width="stretch")

        num = fmt.select_dtypes("number")
        if not num.empty:
            metric = st.selectbox("Compare metric", list(num.columns))
            series = num[metric].dropna().sort_values(ascending=False)
            fig = px.bar(series, color=series.index, color_discrete_map=color_map,
                         labels={"value": metric, "index": "Ticker"})
            fig.update_layout(height=360, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig, config=PLOTLY_CFG)

    st.divider()
    f_t = st.selectbox("Deep dive", active, format_func=label, key="fund_ticker")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Income statement (annual)")
        fin = load_financials(f_t)
        if fin.empty:
            st.info("No income statement for this ticker.")
        else:
            st.dataframe(fin.style.format("{:,.0f}"), width="stretch")
            plot = fin.loc[[r for r in ["Total Revenue", "Net Income"] if r in fin.index]].T.sort_index() / 1e9
            fig = go.Figure([go.Bar(x=plot.index.astype(str), y=plot[col], name=col,
                                    marker_color=PALETTE[i]) for i, col in enumerate(plot.columns)])
            fig.update_layout(barmode="group", height=320, yaxis_title="Billions",
                              margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(fig, config=PLOTLY_CFG)
    with c2:
        st.subheader("Dividend history")
        div = load_dividends(f_t)
        div = div[div.index >= pd.Timestamp(start) - pd.DateOffset(years=5)]
        if div.empty:
            st.info("No dividends recorded.")
        else:
            st.bar_chart(div.rename("Dividend"))

# =====================================================================
# Data
# =====================================================================
with tab_data:
    field = st.radio("Field", ["Close", "Open", "High", "Low", "Volume"], horizontal=True)
    table = data[field][[t for t in active if t in data[field].columns]].sort_index(ascending=False)
    table = table.round(0 if field == "Volume" else 2)
    table.index = table.index.date
    st.dataframe(table, width="stretch", height=420)
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Download prices (CSV)", table.to_csv().encode(),
                       file_name=f"{field.lower()}_{start}_{end}.csv", mime="text/csv")
    d2.download_button("⬇️ Download screener (CSV)", summary.to_csv().encode(),
                       file_name="screener.csv", mime="text/csv")

# =====================================================================
# Footer
# =====================================================================
st.markdown(
    f"""<div class="ct-foot">© {date.today().year} {BRAND['org']} · Built by <b>{BRAND['author']}</b> ·
    Call / WhatsApp <a href="{BRAND['whatsapp']}" target="_blank">{BRAND['phone']}</a> ·
    <a href="{BRAND['site_url']}" target="_blank">{BRAND['site']}</a><br>
    Data from Yahoo Finance via yfinance, for learning and research only, not investment advice.</div>""",
    unsafe_allow_html=True,
)
