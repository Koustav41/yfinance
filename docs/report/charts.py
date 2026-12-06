"""Charts for the business report, in the same palette as the PDF guide."""
import os
import sys
import warnings

warnings.filterwarnings("ignore")
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import analytics as an  # noqa: E402

OUT = os.path.join(HERE, "charts")
os.makedirs(OUT, exist_ok=True)

BLUE, ORANGE, DARK, MUTED, GRID = "#0673F9", "#D17300", "#16191D", "#6b7280", "#e5e7eb"
UP, DOWN = "#16a34a", "#dc2626"
MARKET_COL = {"US Equities": BLUE, "India NSE": ORANGE, "Indices": DARK, "ETFs": "#7c3aed",
              "Crypto": "#db2777", "Commodities & FX": "#0891b2"}

plt.rcParams.update({
    "font.family": "Arial", "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": DARK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True,
    "axes.titleweight": "bold", "axes.titlesize": 10, "axes.titlelocation": "left",
    "legend.frameon": False, "figure.dpi": 200,
})

close = pd.read_csv(os.path.join(HERE, "close.csv"), index_col=0, parse_dates=True)
summ = pd.read_csv(os.path.join(HERE, "summary.csv"), index_col=0)
fund = pd.read_csv(os.path.join(HERE, "fundamentals.csv"), index_col=0)


def months(ax):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 3, 5, 7, 9, 11]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)


# 1. Indices rebased to 100
idx = {"^GSPC": ("S&P 500", BLUE), "^IXIC": ("Nasdaq", "#7c3aed"),
       "^NSEI": ("Nifty 50", ORANGE), "^BSESN": ("Sensex", "#ca8a04")}
fig, ax = plt.subplots(figsize=(7.2, 3.0))
for t, (n, col) in idx.items():
    s = close[t].dropna(); s = s / s.iloc[0] * 100
    ax.plot(s.index, s, color=col, lw=1.6, label=n)
    dy = {"^NSEI": 5, "^BSESN": -6}.get(t, 0)
    ax.annotate(f"{s.iloc[-1]:.0f}", (s.index[-1], s.iloc[-1]), xytext=(4, dy),
                textcoords="offset points", color=col, fontsize=8, va="center")
ax.axhline(100, color=MUTED, lw=.8, ls=":")
ax.set_ylabel("Rebased to 100")
months(ax)
ax.legend(ncol=4, loc="upper left", fontsize=8)
save(fig, "indices.png")

# 2. One-year return, every instrument
s = summ.sort_values("Period Return %")
fig, ax = plt.subplots(figsize=(7.2, 6.4))
cols = [UP if v >= 0 else DOWN for v in s["Period Return %"]]
ax.barh([f"{n} ({t})" for t, n in zip(s.index, s["Name"])], s["Period Return %"], color=cols, height=.7)
for i, v in enumerate(s["Period Return %"]):
    ax.text(v + (1 if v >= 0 else -1), i, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right",
            fontsize=7, color=DARK)
ax.axvline(0, color=DARK, lw=.8)
ax.set_xlim(s["Period Return %"].min() - 14, s["Period Return %"].max() + 14)
ax.set_xlabel("Total return, 5 Dec 2025 to 5 Dec 2026 (%)")
ax.tick_params(axis="y", labelsize=7.5)
ax.grid(axis="y", visible=False)
save(fig, "returns.png")

# 3. Risk vs return by market
fig, ax = plt.subplots(figsize=(7.2, 3.9))
for m, g in summ.groupby("Market"):
    ax.scatter(g["Volatility %"], g["Period Return %"], s=46, color=MARKET_COL[m], label=m,
               alpha=.9, edgecolor="white", lw=.6)
lab = {"XOM": (4, 3), "JNJ": (4, 3), "V": (4, 3), "CL=F": (4, 3), "NVDA": (4, 3), "TSLA": (4, 3),
       "BTC-USD": (4, 3), "SOL-USD": (4, 3), "^GSPC": (-6, 6), "^NSEI": (4, -9), "ICICIBANK.NS": (-52, -3),
       "AAPL": (4, 3), "INFY.NS": (-28, 2), "GC=F": (4, 3), "USDINR=X": (4, 3), "TMPV.NS": (4, -9)}
for t, off in lab.items():
    r = summ.loc[t]
    ax.annotate(t.replace(".NS", "").replace("-USD", "").replace("^", ""), (r["Volatility %"], r["Period Return %"]),
                xytext=off, textcoords="offset points", fontsize=7, color=DARK)
ax.axhline(0, color=DARK, lw=.7)
ax.set_xlabel("Annualised volatility (%)"); ax.set_ylabel("One-year return (%)")
ax.legend(fontsize=7.5, ncol=3, loc="lower left")
save(fig, "risk_return.png")

# 4. Drawdowns
dd_t = {"^GSPC": ("S&P 500", BLUE), "^NSEI": ("Nifty 50", ORANGE), "GC=F": ("Gold", "#ca8a04"),
        "NVDA": ("NVIDIA", "#7c3aed"), "BTC-USD": ("Bitcoin", "#db2777")}
fig, ax = plt.subplots(figsize=(7.2, 3.0))
for t, (n, col) in dd_t.items():
    p = close[t].dropna(); d = (p / p.cummax() - 1) * 100
    ax.plot(d.index, d, color=col, lw=1.3, label=n)
ax.set_ylabel("Fall from running peak (%)")
months(ax)
ax.legend(ncol=5, loc="lower left", fontsize=8)
save(fig, "drawdowns.png")

# 5. Sector average returns, US vs India
eq = summ[summ["Market"].isin(["US Equities", "India NSE"])]
sec = eq.groupby(["Sector", "Market"])["Period Return %"].mean().unstack()
sec = sec.loc[sec.mean(axis=1).sort_values().index]
fig, ax = plt.subplots(figsize=(7.2, 2.9))
y = np.arange(len(sec)); h = .38
for j, (m, col) in enumerate([("US Equities", BLUE), ("India NSE", ORANGE)]):
    vals = sec[m]
    ax.barh(y + (j - .5) * h, vals.fillna(0), height=h, color=col, label=m.replace(" Equities", ""))
    for yi, v in zip(y, vals):
        if pd.notna(v):
            ax.text(v + (1 if v >= 0 else -1), yi + (j - .5) * h, f"{v:+.0f}%", va="center",
                    ha="left" if v >= 0 else "right", fontsize=7)
ax.set_yticks(y); ax.set_yticklabels(sec.index)
ax.axvline(0, color=DARK, lw=.8); ax.set_xlim(-38, 55)
ax.set_xlabel("Average one-year return of tracked stocks (%)")
ax.grid(axis="y", visible=False); ax.legend(fontsize=8, loc="lower right")
save(fig, "sectors.png")

# 6. Correlation heatmap
ct = {"^GSPC": "S&P 500", "^NSEI": "Nifty 50", "NVDA": "NVIDIA", "XOM": "Exxon", "BTC-USD": "Bitcoin",
      "GC=F": "Gold", "CL=F": "Crude oil", "USDINR=X": "USD/INR"}
corr = an.returns(close[list(ct)]).corr().rename(index=ct, columns=ct)
fig, ax = plt.subplots(figsize=(5.6, 4.4))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(ct))); ax.set_xticklabels(corr.columns, rotation=40, ha="right")
ax.set_yticks(range(len(ct))); ax.set_yticklabels(corr.index)
for i in range(len(ct)):
    for j in range(len(ct)):
        v = corr.iat[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7, color="white" if abs(v) > .55 else DARK)
ax.grid(False)
fig.colorbar(im, ax=ax, fraction=.04, pad=.02)
save(fig, "correlation.png")

# 7. Quarterly returns heat table
qt = {"^GSPC": "S&P 500", "^IXIC": "Nasdaq", "^NSEI": "Nifty 50", "BTC-USD": "Bitcoin",
      "GC=F": "Gold", "CL=F": "Crude oil"}
q = close[list(qt)].ffill().resample("QE").last()
first = close[list(qt)].ffill().bfill().iloc[[0]]
q = pd.concat([first, q]).pct_change().iloc[1:] * 100
q.index = ["Dec 2025*", "Q1 2026", "Q2 2026", "Q3 2026", "Q4 to 5 Dec"][: len(q)]
q = q.drop(index="Dec 2025*", errors="ignore").rename(columns=qt).T
fig, ax = plt.subplots(figsize=(6.4, 2.6))
lim = 50
ax.imshow(q.clip(-lim, lim), cmap="RdYlGn", vmin=-lim, vmax=lim, aspect="auto")
ax.set_xticks(range(q.shape[1])); ax.set_xticklabels(q.columns)
ax.set_yticks(range(q.shape[0])); ax.set_yticklabels(q.index)
for i in range(q.shape[0]):
    for j in range(q.shape[1]):
        v = q.iat[i, j]
        ax.text(j, i, f"{v:+.1f}%", ha="center", va="center", fontsize=8,
                color="white" if abs(v) > 35 else DARK)
ax.grid(False); ax.tick_params(length=0)
for sp in ax.spines.values():
    sp.set_visible(False)
save(fig, "quarterly.png")
q.round(1).to_csv(os.path.join(HERE, "quarterly.csv"))

# 8. Forward P/E vs one-year return (equities)
f = fund.join(summ[["Period Return %", "Market"]])
f = f[pd.to_numeric(f["Forward P/E"], errors="coerce").between(0, 60)]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
for m, g in f.groupby("Market"):
    ax.scatter(g["Forward P/E"], g["Period Return %"], s=46, color=MARKET_COL[m], label=m,
               edgecolor="white", lw=.6)
    off = {"META": (-26, 4), "MSFT": (4, 4), "GOOGL": (4, 4), "RELIANCE.NS": (4, -9),
           "NVDA": (4, 4), "TMPV.NS": (4, -9), "ITC.NS": (4, -9), "INFY.NS": (4, -9)}
    for t, r in g.iterrows():
        ax.annotate(t.replace(".NS", ""), (r["Forward P/E"], r["Period Return %"]), xytext=off.get(t, (4, 3)),
                    textcoords="offset points", fontsize=7)
ax.axhline(0, color=DARK, lw=.7)
ax.set_xlabel("Forward P/E"); ax.set_ylabel("One-year return (%)")
ax.legend(fontsize=8)
save(fig, "valuation.png")
print("charts:", sorted(os.listdir(OUT)))
