"""Technical indicators and performance / risk metrics."""

import numpy as np
import pandas as pd


# ---------- indicators (operate on a single price Series) ----------

def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n).mean()


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def bollinger(s: pd.Series, n: int = 20, k: float = 2.0):
    mid = sma(s, n)
    sd = s.rolling(n).std()
    return mid + k * sd, mid, mid - k * sd


def rsi(s: pd.Series, n: int = 14) -> pd.Series:
    delta = s.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def macd(s: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    line = ema(s, fast) - ema(s, slow)
    sig = ema(line, signal)
    return line, sig, line - sig


# ---------- performance metrics (operate on a price DataFrame) ----------

def returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Bar returns per ticker over that ticker's own trading days.

    Crypto trades at weekends, so a mixed frame has NaN stock prices on Saturdays
    and Sundays. Computing per column (after dropna) avoids counting those gaps
    as 0% returns, which would understate volatility.
    """
    return prices.apply(lambda s: s.dropna().pct_change()).dropna(how="all")


def periods_for(ticker: str, periods_per_year: int) -> int:
    """Crypto trades 365 days a year; everything else ~252 on a daily interval."""
    return 365 if periods_per_year == 252 and ticker.endswith("-USD") else periods_per_year


def normalize(prices: pd.DataFrame, base: float = 100.0) -> pd.DataFrame:
    return prices.div(prices.bfill().iloc[0]).mul(base)


def drawdown(prices: pd.DataFrame) -> pd.DataFrame:
    return prices / prices.cummax() - 1


def summary_table(prices: pd.DataFrame, periods_per_year: int, rf: float = 0.0) -> pd.DataFrame:
    """One row per ticker with return, volatility, Sharpe, drawdown etc."""
    rets = returns(prices)
    rows = []
    for t in prices.columns:
        p = prices[t].dropna()
        r = rets[t].dropna()
        if len(p) < 2:
            continue
        ppy = periods_for(t, periods_per_year)
        years = max((p.index[-1] - p.index[0]).days / 365.25, 1e-9)
        total = p.iloc[-1] / p.iloc[0] - 1
        cagr = (1 + total) ** (1 / years) - 1 if years >= 0.9 else np.nan
        vol = r.std() * np.sqrt(ppy)
        ann_ret = r.mean() * ppy
        sharpe = (ann_ret - rf) / vol if vol else np.nan
        downside = r[r < 0].std() * np.sqrt(ppy)
        sortino = (ann_ret - rf) / downside if downside else np.nan
        rows.append({
            "Ticker": t,
            "Last Price": p.iloc[-1],
            "Change %": (p.iloc[-1] / p.iloc[-2] - 1) * 100,
            "Period Return %": total * 100,
            "CAGR %": cagr * 100,
            "Volatility %": vol * 100,
            "Sharpe": sharpe,
            "Sortino": sortino,
            "Max Drawdown %": drawdown(p.to_frame()).min().iloc[0] * 100,
            "Best Period %": r.max() * 100,
            "Worst Period %": r.min() * 100,
            "Period High": p.max(),
            "Period Low": p.min(),
        })
    return pd.DataFrame(rows).set_index("Ticker") if rows else pd.DataFrame()
