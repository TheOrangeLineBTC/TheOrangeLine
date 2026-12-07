"""Episode 10: Bitcoin's Realized Price.

Run it:   python episodes/10-realized-price/realized_price.py
It downloads Bitcoin's daily price and realized price from Bitview (free, no key), prints a few facts
from the video, and saves chart.png next to this file.

Realized price = realized cap / coins in circulation. The realized cap values every coin at the price
on the day it last moved on the blockchain (instead of today's price), so the realized price is roughly
what holders paid, on average. Computing it yourself means reading every transaction from a Bitcoin node;
Bitview does that and publishes the result.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,realized_price,price:   python realized_price.py --csv bitview.csv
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
GREEN, RED = "#16C784", "#EA3943"

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,realized_price,price) instead of the API")
args = ap.parse_args()

# 1. Two daily series: the realized price and the closing price. The last value is today (still moving).
if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
else:
    cols = {}
    for col, series in (("realized_price", "realized_price"), ("price", "price_close")):
        values = requests.get(API.format(series), timeout=60).json()["data"]
        cols[col] = pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)
    df = pd.DataFrame(cols)
df = df.dropna()
df = df[(df > 0).all(axis=1)]["2011-01-01":]
df["ratio"] = df.price / df.realized_price
today = df.index[-1]
now = df.iloc[-1]
print(f"{today:%Y-%m-%d}   price {now.price:,.0f}   realized price {now.realized_price:,.0f}   "
      f"({now.ratio - 1:+.0%} vs. realized price)")
print(f"Days above the realized price since 2011: {(df.ratio >= 1).mean():.0%}")

# 2. Every stretch below the realized price (dips less than 60 days apart count as one stretch).
below = df.ratio < 1
stretches, prev = [], None
for t in below[below].index:
    if prev is None or (t - prev).days > 60:
        stretches.append([t, t])
    else:
        stretches[-1][1] = t
    prev = t


def later(t, days):
    t2 = t + pd.Timedelta(days=days)
    return f"{df.price[t2] / df.price[t] - 1:+.0%}" if t2 in df.index else "n/a"


print("\nStretches below the realized price:")
print("  first day    last day     worst below   further drop after first day   1y later   2y later")
for a, b in stretches:
    seg = df[a:b]
    print(f"  {a:%Y-%m-%d}   {b:%Y-%m-%d}   {1 - seg.ratio.min():10.0%}   {1 - seg.price.min() / df.price[a]:28.0%}"
          f"   {later(a, 365):>8s}   {later(a, 730):>8s}")

# 3. How far above it the price ran at each cycle top.
print("\nCycle tops (price / realized price):")
for a, b in [("2013", "2014"), ("2017", "2018"), ("2021", "2022"), ("2025", "2026")]:
    t = df.price[a:b].idxmax()
    print(f"  {t:%Y-%m-%d}   {df.price[t]:>9,.0f}   {df.ratio[t]:.1f}x")

# --- The chart: price and realized price since 2011, log scale, green above / red below ----------
style.apply()
fig, ax = plt.subplots(figsize=(12, 6.5), dpi=160)
d = df["2011-06-01":]   # the chart starts once the price was above $1
ax.fill_between(d.index, d.price, d.realized_price, where=d.ratio >= 1, color=GREEN, alpha=0.18, lw=0, interpolate=True)
ax.fill_between(d.index, d.price, d.realized_price, where=d.ratio < 1, color=RED, alpha=0.35, lw=0, interpolate=True)
ax.plot(d.index, d.price, color=style.PRICE, lw=0.9, label="Price")
ax.plot(d.index, d.realized_price, color=style.FEATURED, lw=2, label="Realized price")
ax.set_yscale("log")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.set_xlim(d.index[0], d.index[-1])
ax.legend(loc="upper left", frameon=False)
ax.set_title("Bitcoin: price vs. realized price", loc="left", pad=24)
ax.text(0, 1.01, f"Green: price above the realized price. Red: below. Daily, to {today:%b %d, %Y}. {CREDIT}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
