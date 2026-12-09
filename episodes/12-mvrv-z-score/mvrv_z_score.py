"""Episode 12: Bitcoin's MVRV Z-Score.

Run it:   python episodes/12-mvrv-z-score/mvrv_z_score.py
It downloads Bitcoin's daily market cap and realized cap from Bitview (free, no key), prints a few facts
from the video, and saves chart.png next to this file.

MVRV Z-Score = (market cap - realized cap) / standard deviation of the market cap.
The standard deviation uses all market-cap history up to each day (an expanding window), so each day
only uses what was known on that day. Below 0 is the same thing as an MVRV ratio below 1 (see Episode 11).

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price,market_cap,realized_cap:   python mvrv_z_score.py --csv bitview.csv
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
# zones, read as valuation: green = cheap against the cost basis, red = overheated
ZONES = [(-99, 0, "#16C784", "below 0"), (0, 2, "#A3D93F", "0 to 2"), (2, 4, "#F2C94C", "2 to 4"),
         (4, 7, "#F08A24", "4 to 7"), (7, 99, "#EA3943", "above 7")]

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price,market_cap,realized_cap) instead of the API")
args = ap.parse_args()

# 1. Three daily series. The last value is today (still moving).
if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
else:
    cols = {}
    for col, series in (("price", "price_close"), ("market_cap", "market_cap"), ("realized_cap", "realized_cap")):
        values = requests.get(API.format(series), timeout=60).json()["data"]
        cols[col] = pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)
    df = pd.DataFrame(cols)
df = df[["price", "market_cap", "realized_cap"]].dropna()
df = df[(df > 0).all(axis=1)]

# 2. The Z-Score: the gap between the two caps, measured in standard deviations of all market-cap history so far
df["spread"] = df.market_cap.expanding().std(ddof=0)
df["z"] = (df.market_cap - df.realized_cap) / df.spread
df = df["2011-01-01":]
today, now = df.index[-1], df.iloc[-1]
print(f"{today:%Y-%m-%d}   market cap ${now.market_cap/1e9:,.0f}B   realized cap ${now.realized_cap/1e9:,.0f}B   "
      f"gap ${(now.market_cap-now.realized_cap)/1e9:,.0f}B   spread ${now.spread/1e9:,.0f}B   Z-Score {now.z:.2f}")

# 3. Share of days in each zone since 2011
print("\nShare of days in each zone:")
for lo, hi, _, name in ZONES:
    print(f"  {name:>8s}  {((df.z > lo) & (df.z <= hi)).mean():5.1%}")

# 4. Lowest and highest reading of each cycle
print("\nCycle lows and highs:")
for a, b in [("2011-06", "2012-06"), ("2014-06", "2015-12"), ("2018-06", "2019-06"), ("2020-02", "2020-05"), ("2022", "2023-03")]:
    t = df.z[a:b].idxmin()
    print(f"  low   {t:%Y-%m-%d}   {df.z[t]:5.2f}   price {df.price[t]:,.0f}")
for a, b in [("2011", "2011-12"), ("2013-10", "2014-01"), ("2017-10", "2018-01"), ("2021", "2021-06"),
             ("2021-07", "2021-12"), ("2024-07", "2025-12")]:
    t = df.z[a:b].idxmax()
    print(f"  high  {t:%Y-%m-%d}   {df.z[t]:5.2f}   price {df.price[t]:,.0f}")
print(f"  Last day above 7: {df[df.z > 7].index.max():%Y-%m-%d}   above 4: {df[df.z > 4].index.max():%Y-%m-%d}")

# 5. The divisor keeps growing
print("\nSpread (standard deviation of market cap) at each top:")
for t in ["2013-12-04", "2017-12-16", "2021-11-09", "2025-10-06"]:
    print(f"  {t}   ${df.spread[t]/1e9:,.1f}B")

# 6. What came next: the price a year later, from every day in a zone
year_later = df.price.shift(-365) / df.price - 1
for name, mask in (("below 0", df.z < 0), ("above 7", df.z > 7)):
    x = year_later[mask].dropna()
    print(f"\nFrom days {name}: higher a year later {(x > 0).mean():.0%} of the time, median {x.median():+.0%} ({len(x)} days)")

# --- The chart: price on top (log), Z-Score below with its zones (linear) ----------------------
style.apply()
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 8), dpi=160, sharex=True, gridspec_kw={"height_ratios": [1, 1.2]})
d = df["2011-06-01":]
a1.plot(d.index, d.price, color=style.PRICE, lw=0.9, label="Price")
a1.set_yscale("log")
a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
a1.legend(loc="upper left", frameon=False)
a1.set_title("Bitcoin: the MVRV Z-Score", loc="left", pad=24)
a1.text(0, 1.01, f"Daily, to {today:%b %d, %Y}. {CREDIT}", transform=a1.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
lo_y, hi_y = -1.5, 11
for lo, hi, color, _ in ZONES:
    a2.axhspan(max(lo, lo_y), min(hi, hi_y), color=color, alpha=0.12, lw=0)
for lo, hi, color, _ in ZONES:   # the line, coloured by zone
    m = d.z.where((d.z > lo) & (d.z <= hi) | (d.z.shift() > lo) & (d.z.shift() <= hi))
    a2.plot(d.index, m, color=color, lw=1.1)
a2.axhline(0, color=style.TEXT_QUIET, lw=1)
a2.set_ylim(lo_y, hi_y)
a2.set_yticks([0, 2, 4, 7, 10])
a2.set_ylabel("MVRV Z-Score")
a2.set_xlim(d.index[0], d.index[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
