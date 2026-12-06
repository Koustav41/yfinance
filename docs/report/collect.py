"""Pull 1 year of data for the full universe and save metrics for the business report."""
import json, os, sys, warnings
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from datetime import date, timedelta
import pandas as pd, yfinance as yf
import analytics as an
from config import UNIVERSE, FUNDAMENTAL_FIELDS

END = date(2026, 12, 5); START = END - timedelta(days=365)
tick = list(UNIVERSE)
raw = yf.download(tick, start=START, end=END + timedelta(days=1), auto_adjust=True, progress=False, group_by="column")
close = raw["Close"]; close.index = pd.to_datetime(close.index).tz_localize(None)
close.to_csv(f"{HERE}/close.csv"); raw["Volume"].to_csv(f"{HERE}/volume.csv")

# crypto trades 7 days; align everything to US/IN business days for comparability of the summary
summ = an.summary_table(close, 252, rf=0.04)
summ["Name"] = [UNIVERSE[t][0] for t in summ.index]
summ["Market"] = [UNIVERSE[t][1] for t in summ.index]
summ["Sector"] = [UNIVERSE[t][2] for t in summ.index]
# quarterly returns
q = close.resample("QE").last()
summ.to_csv(f"{HERE}/summary.csv")
close.ffill().resample("ME").last().pct_change().to_csv(f"{HERE}/monthly.csv")

eq = [t for t, v in UNIVERSE.items() if v[1] in ("US Equities", "India NSE")]
rows = []
for t in eq:
    try: info = yf.Ticker(t).info
    except Exception: info = {}
    rows.append({"Ticker": t, **{lab: info.get(k) for k, lab in FUNDAMENTAL_FIELDS.items()}})
pd.DataFrame(rows).to_csv(f"{HERE}/fundamentals.csv", index=False)
print(summ[["Name","Market","Period Return %","Volatility %","Sharpe","Max Drawdown %"]].sort_values("Period Return %", ascending=False).round(2).to_string())
print("rows", len(close), close.index[0].date(), close.index[-1].date())
