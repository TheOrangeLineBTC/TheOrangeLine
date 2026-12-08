"""Episode 11: Bitcoin's MVRV ratio (Market Value to Realized Value).

Run it:   python episodes/11-mvrv-ratio/mvrv_ratio.py
It downloads Bitcoin's daily price and realized price from Bitview (free, no key), prints a few facts
from the video, and saves chart.png next to this file.

MVRV = market cap / realized cap = price / realized price. The realized cap values every coin at the price
on the day it last moved on the blockchain (see Episode 10), so MVRV says how far the price sits from the
market's rough cost basis: below 1, the average coin is worth less than it last moved for.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,realized_price,price:   python mvrv_ratio.py --csv bitview.csv
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style

API = "https://bitview.space/api/series/{}/day1"   # one value per day, the first is 2009-01-01
CREDIT = "Data: Bitview (bitview.space), CC BY 4.0"
# zones, read as valuation: green = cheap against the cost basis, red = overheated
ZONES = [(0, 1, "#16C784", "below 1"), (1, 1.5, "#A3D93F", "1 to 1.5"), (1.5, 2.5, "#F2C94C", "1.5 to 2.5"),
         (2.5, 3.5, "#F08A24", "2.5 to 3.5"), (3.5, 99, "#EA3943", "above 3.5")]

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
df["mvrv"] = df.price / df.realized_price
today, now = df.index[-1], df.iloc[-1]
print(f"{today:%Y-%m-%d}   price {now.price:,.0f}   realized price {now.realized_price:,.0f}   MVRV {now.mvrv:.2f}")

# 2. Share of days in each zone since 2011
print("\nShare of days in each zone:")
for lo, hi, _, name in ZONES:
    print(f"  {name:>10s}  {((df.mvrv > lo) & (df.mvrv <= hi)).mean():4.0%}")

# 3. Lowest and highest reading of each cycle
print("\nCycle lows and highs:")
for a, b in [("2011-06", "2012-06"), ("2014-06", "2015-12"), ("2018-06", "2019-06"), ("2020-02", "2020-05"), ("2022", "2023-03")]:
    t = df.mvrv[a:b].idxmin()
    print(f"  low   {t:%Y-%m-%d}   {df.mvrv[t]:.2f}   price {df.price[t]:,.0f}")
for a, b in [("2011", "2011-12"), ("2013-10", "2014-01"), ("2017-10", "2018-01"), ("2021", "2021-12"), ("2024", "2024-12")]:
    t = df.mvrv[a:b].idxmax()
    print(f"  high  {t:%Y-%m-%d}   {df.mvrv[t]:.2f}   price {df.price[t]:,.0f}")
print(f"  Last day above 3.5: {df[df.mvrv > 3.5].index.max():%Y-%m-%d}")

# 4. What came next: the price a year later, from every day in a zone
year_later = df.price.shift(-365) / df.price - 1
for name, mask in (("below 1", df.mvrv < 1), ("above 3.5", df.mvrv > 3.5)):
    x = year_later[mask].dropna()
    print(f"\nFrom days {name}: higher a year later {(x > 0).mean():.0%} of the time, median {x.median():+.0%} ({len(x)} days)")

# --- The chart: price on top, MVRV below with its zones (both log scale) -----------------------
style.apply()
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 8), dpi=160, sharex=True, gridspec_kw={"height_ratios": [1, 1.2]})
d = df["2011-06-01":]
a1.plot(d.index, d.price, color=style.PRICE, lw=0.9, label="Price")
a1.plot(d.index, d.realized_price, color=style.FEATURED, lw=2, label="Realized price")
a1.set_yscale("log")
a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
a1.legend(loc="upper left", frameon=False)
a1.set_title("Bitcoin: the MVRV ratio (price / realized price)", loc="left", pad=24)
a1.text(0, 1.01, f"Daily, to {today:%b %d, %Y}. {CREDIT}", transform=a1.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
lo_y, hi_y = 0.2, 14
for lo, hi, color, _ in ZONES:
    a2.axhspan(max(lo, lo_y), min(hi, hi_y), color=color, alpha=0.12, lw=0)
for lo, hi, color, _ in ZONES:   # the line, coloured by zone
    m = d.mvrv.where((d.mvrv > lo) & (d.mvrv <= hi) | (d.mvrv.shift() > lo) & (d.mvrv.shift() <= hi))
    a2.plot(d.index, m, color=color, lw=1.1)
a2.axhline(1, color=style.TEXT_QUIET, lw=1)
a2.set_yscale("log")
a2.set_ylim(lo_y, hi_y)
a2.set_yticks([0.25, 0.5, 1, 1.5, 2.5, 3.5, 8])
a2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
a2.set_ylabel("MVRV")
a2.set_xlim(d.index[0], d.index[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
