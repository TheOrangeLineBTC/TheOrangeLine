"""Episode 16: Bitcoin's SOPR (Spent Output Profit Ratio).

Run it:   python episodes/16-sopr/sopr.py
It downloads Bitcoin's daily price and SOPR (all coins, short-term and long-term holders) from Bitview
(free, no key), prints a few facts from the video, and saves chart.png next to this file.

SOPR = what the coins moved today sold for / what the same coins were worth when they last moved.
  above 1: coins are being sold at a profit, on average; below 1: at a loss; 1 = break even.
The daily number is noisy, so the video (and this script) use the 7-day version: one week of spending in one ratio.
Short-term holders = coins that moved in the last 155 days; long-term holders = everything older.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price,sopr_1w:   python sopr.py --csv sopr.csv
(the holder panel is skipped offline).
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style

API = "https://bitview.space/api/series/{}/day1"   # one value per day, the first is 2009-01-01
CREDIT = "Data: Bitview (bitview.space), CC BY 4.0"
GRN, ORG, BLUE = "#16C784", "#F08A24", "#5AB0F0"


def bitview(series):
    values = requests.get(API.format(series), timeout=60).json()["data"]
    return pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)


ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price,sopr_1w) instead of the API")
args = ap.parse_args()

# 1. Daily price and 7-day SOPR. The last value is today (still moving).
if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
    holders = None
else:
    df = pd.DataFrame({"price": bitview("price_close"), "sopr_1w": bitview("sopr_1w"), "sopr_24h": bitview("sopr_24h")})
    holders = pd.DataFrame({"sth": bitview("sth_sopr_1w"), "lth": bitview("lth_sopr_1w")})
df = df.dropna(subset=["price", "sopr_1w"])
df = df[(df.price > 0) & (df.sopr_1w > 0)]["2012-01-01":]
s, today = df.sopr_1w, df.index[-1]
print(f"{today:%Y-%m-%d}   price {df.price.iloc[-1]:,.0f}   7-day SOPR {s.iloc[-1]:.3f}")

# 2. Current streaks below 1 and below 0.96
for level in (1, 0.96):
    above = s[s >= level]
    since = above.index[-1] + pd.Timedelta(days=1) if len(above) else s.index[0]
    print(f"Below {level}: since {since:%Y-%m-%d} ({(today - since).days + 1} days)" if since <= today else f"Above {level} today")
runs = (s < 0.96).astype(int).groupby((s >= 0.96).cumsum()).sum()
print(f"Longest run below 0.96 since 2012: {runs.max()} days")
this_year = s[str(today.year)]
print(f"{today.year}: below 1 on {(this_year < 1).sum()} of {len(this_year)} days")

# 3. Deepest dips below 0.96, one per year
print("\nDeepest 7-day SOPR of each year with a reading below 0.96:")
for y, grp in s[s < 0.96].groupby(s[s < 0.96].index.year):
    t = grp.idxmin()
    print(f"  {t:%Y-%m-%d}   {grp.min():.3f}   price {df.price[t]:,.0f}")

# 4. What came next: the price a year later
year_later = df.price.shift(-365) / df.price - 1
for name, mask in (("any day", s > 0), ("SOPR below 1", s < 1), ("SOPR below 0.96", s < 0.96)):
    x = year_later[mask].dropna()
    print(f"From {name}: higher a year later {(x > 0).mean():.0%} of the time, median {x.median():+.0%} ({len(x)} days)")

# 5. Short-term vs. long-term holders
if holders is not None:
    h = holders.dropna()["2012-01-01":]
    print(f"\nToday: short-term holder SOPR {h.sth.iloc[-1]:.2f}, long-term holder SOPR {h.lth.iloc[-1]:.2f}")
    print("Days per year with long-term holder SOPR below 1:")
    print("  " + ", ".join(f"{y}: {n}" for y, n in (h.lth < 1).groupby(h.index.year).sum().items()))

# --- The chart: price on top, 7-day SOPR below around the break-even line ------------------------
style.apply()
rows = 3 if holders is not None else 2
fig, axes = plt.subplots(rows, 1, figsize=(12, 4 + 3 * rows), dpi=160, sharex=True,
                         gridspec_kw={"height_ratios": [1, 1.2, 1][:rows]})
a1, a2 = axes[0], axes[1]
a1.plot(df.index, df.price, color=style.PRICE, lw=0.9)
a1.set_yscale("log")
a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
a1.set_title("Bitcoin: SOPR (spent at a profit above 1, at a loss below 1)", loc="left", pad=24)
a1.text(0, 1.01, f"Daily, to {today:%b %d, %Y}. {CREDIT}", transform=a1.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
a2.axhspan(0.9, 1, color=GRN, alpha=0.10, lw=0)
a2.axhspan(1, 1.1, color=ORG, alpha=0.08, lw=0)
a2.plot(df.index, s.where(s >= 1), color=ORG, lw=0.9)
a2.plot(df.index, s.where(s < 1), color=GRN, lw=0.9)
a2.axhline(1, color=style.TEXT_QUIET, lw=1)
a2.axhline(0.96, color=GRN, lw=1, ls="--")
a2.set_ylim(0.9, 1.1)
a2.set_ylabel("SOPR, 7-day")
if holders is not None:
    a3 = axes[2]
    a3.plot(h.index, h.lth.rolling(30, min_periods=10).mean(), color=style.FEATURED, lw=1.2, label="Long-term holders (30-day avg)")
    a3.plot(h.index, h.sth, color=BLUE, lw=1.0, label="Short-term holders")
    a3.axhline(1, color=style.TEXT_QUIET, lw=1)
    a3.set_yscale("log")
    a3.set_ylim(0.4, 12)
    a3.set_ylabel("Holder SOPR")
    a3.legend(loc="upper left", frameon=False)
axes[-1].set_xlim(df.index[0], df.index[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
