"""Data access layer: every call to yfinance goes through here and is cached."""

from datetime import date, timedelta
from typing import Dict, List

import pandas as pd
import streamlit as st
import yfinance as yf

from config import FUNDAMENTAL_FIELDS

FIELDS = ["Open", "High", "Low", "Close", "Volume"]


@st.cache_data(ttl=3600, show_spinner=False)
def load_prices(tickers: tuple, start: date, end: date, interval: str) -> Dict[str, pd.DataFrame]:
    """Download OHLCV history and return {field: DataFrame[date x ticker]}."""
    if not tickers:
        return {}
    raw = yf.download(
        list(tickers),
        start=start,
        end=end + timedelta(days=1),  # yfinance end date is exclusive
        interval=interval,
        auto_adjust=True,
        progress=False,
        group_by="column",
        threads=True,
    )
    if raw is None or raw.empty:
        return {}

    # Single-ticker downloads can come back with flat columns
    if not isinstance(raw.columns, pd.MultiIndex):
        raw.columns = pd.MultiIndex.from_product([raw.columns, [tickers[0]]])

    out = {}
    for f in FIELDS:
        if f in raw.columns.get_level_values(0):
            df = raw[f].copy()
            df.index = pd.to_datetime(df.index).tz_localize(None)
            out[f] = df.dropna(how="all")
    # Drop tickers that returned no data at all
    if "Close" in out:
        valid = [t for t in out["Close"].columns if out["Close"][t].notna().any()]
        out = {f: d[[c for c in valid if c in d.columns]] for f, d in out.items()}
    return out


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def load_info(ticker: str) -> dict:
    """Fundamental snapshot for one ticker (empty dict if unavailable)."""
    try:
        info = yf.Ticker(ticker).info or {}
    except Exception:
        return {}
    return {label: info.get(key) for key, label in FUNDAMENTAL_FIELDS.items()}


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def load_dividends(ticker: str) -> pd.Series:
    try:
        s = yf.Ticker(ticker).dividends
        s.index = pd.to_datetime(s.index).tz_localize(None)
        return s
    except Exception:
        return pd.Series(dtype=float)


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def load_financials(ticker: str) -> pd.DataFrame:
    """Annual income statement (rows = line items, columns = fiscal years)."""
    try:
        df = yf.Ticker(ticker).income_stmt
        if df is None or df.empty:
            return pd.DataFrame()
        df.columns = [c.year if hasattr(c, "year") else c for c in df.columns]
        keep = [r for r in ["Total Revenue", "Gross Profit", "Operating Income",
                            "Net Income", "EBITDA", "Diluted EPS"] if r in df.index]
        return df.loc[keep]
    except Exception:
        return pd.DataFrame()


def load_many_info(tickers: List[str]) -> pd.DataFrame:
    rows = []
    for t in tickers:
        info = load_info(t)
        if info:
            rows.append({"Ticker": t, **info})
    return pd.DataFrame(rows)
