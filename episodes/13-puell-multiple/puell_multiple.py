"""Episode 13: Bitcoin's Puell Multiple.

Run it:   python episodes/13-puell-multiple/puell_multiple.py
It downloads Bitcoin's daily price and the dollar value of newly mined coins from Bitview (no key needed),
prints a few facts from the video, and saves chart.png next to this file.

Puell Multiple = dollar value of the coins mined today (block subsidy, fees left out) / its 365-day average.
The daily value jumps with the number of blocks found each day, so the chart draws a 7-day average;
the printed numbers are daily values.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price,subsidy_usd:   python puell_multiple.py --csv bitview.csv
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
# zones, read as valuation: green = miners earning far below normal, red = far above (overheated)
ZONES = [(0, 0.5, "#16C784", "below 0.5"), (0.5, 1, "#A3D93F", "0.5 to 1"), (1, 2, "#F2C94C", "1 to 2"),
         (2, 4, "#F08A24", "2 to 4"), (4, 99, "#EA3943", "above 4")]
HALVINGS = ["2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20"]

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price,subsidy_usd) instead of the API")
args = ap.parse_args()

# 1. Two daily series. The last value is today (still moving).
if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
else:
    cols = {}
    for col, series in (("price", "price_close"), ("subsidy_usd", "subsidy_sum_24h_usd")):
        values = requests.get(API.format(series), timeout=60).json()["data"]
        cols[col] = pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)
    df = pd.DataFrame(cols)
df = df[["price", "subsidy_usd"]].dropna()
df = df[(df > 0).all(axis=1)]

# 2. The Puell Multiple: today's mined value against its own 365-day average
df["avg"] = df.subsidy_usd.rolling(365).mean()
df["puell"] = df.subsidy_usd / df.avg
df["puell_7d"] = df.puell.rolling(7, min_periods=1).mean()
df = df.dropna()
today, now = df.index[-1], df.iloc[-1]
print(f"{today:%Y-%m-%d}   mined ${now.subsidy_usd/1e6:,.1f}M   365-day average ${now.avg/1e6:,.1f}M   "
      f"Puell Multiple {now.puell:.2f}")

# 3. Share of days in each zone
print("\nShare of days in each zone:")
for lo, hi, _, name in ZONES:
    print(f"  {name:>9s}  {((df.puell > lo) & (df.puell <= hi)).mean():5.1%}")

# 4. Lowest and highest reading of each cycle, and the drop after each halving
print("\nCycle lows and highs:")
for a, b in [("2011-06", "2012-06"), ("2014-06", "2015-12"), ("2018-06", "2019-06"), ("2020-02", "2020-12"), ("2022", "2023-03")]:
    t = df.puell[a:b].idxmin()
    print(f"  low   {t:%Y-%m-%d}   {df.puell[t]:5.2f}   price {df.price[t]:,.0f}")
for a, b in [("2013-01", "2014-01"), ("2017-06", "2018-01"), ("2021", "2021-12"), ("2024-01", "2024-06"), ("2024-07", "2025-12")]:
    t = df.puell[a:b].idxmax()
    print(f"  high  {t:%Y-%m-%d}   {df.puell[t]:5.2f}   price {df.price[t]:,.0f}")
print(f"  Last day above 4: {df[df.puell > 4].index.max():%Y-%m-%d}   below 0.5: {df[df.puell < 0.5].index.max():%Y-%m-%d}")
print("\nAfter each halving (lowest reading within 150 days):")
for h in HALVINGS:
    w = df.puell[h:pd.Timestamp(h) + pd.Timedelta(days=150)]
    print(f"  {h}   day before {df.puell[:h].iloc[-2]:.2f}   low {w.min():.2f} on {w.idxmin():%Y-%m-%d}")

# 5. What came next: the price a year later, from every day in a zone
year_later = df.price.shift(-365) / df.price - 1
for name, mask in (("below 0.5", df.puell < 0.5), ("above 4", df.puell > 4)):
    x = year_later[mask].dropna()
    print(f"\nFrom days {name}: higher a year later {(x > 0).mean():.0%} of the time, median {x.median():+.0%} ({len(x)} days)")

# --- The chart: price on top (log), Puell Multiple below with its zones (log) -------------------
style.apply()
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 8), dpi=160, sharex=True, gridspec_kw={"height_ratios": [1, 1.2]})
d = df
a1.plot(d.index, d.price, color=style.PRICE, lw=0.9, label="Price")
a1.set_yscale("log")
a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
a1.legend(loc="upper left", frameon=False)
a1.set_title("Bitcoin: the Puell Multiple", loc="left", pad=24)
a1.text(0, 1.01, f"Daily, to {today:%b %d, %Y}. {CREDIT}", transform=a1.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
lo_y, hi_y = 0.2, 14
for lo, hi, color, _ in ZONES:
    a2.axhspan(max(lo, lo_y), min(hi, hi_y), color=color, alpha=0.12, lw=0)
for lo, hi, color, _ in ZONES:   # the 7-day average, coloured by zone
    p = d.puell_7d
    m = p.where((p > lo) & (p <= hi) | (p.shift() > lo) & (p.shift() <= hi))
    a2.plot(d.index, m, color=color, lw=1.1)
for h in HALVINGS:
    a2.axvline(pd.Timestamp(h), color=style.TEXT_QUIET, lw=0.8, ls="--")
a2.set_yscale("log")
a2.set_ylim(lo_y, hi_y)
a2.set_yticks([0.25, 0.5, 1, 2, 4, 8])
a2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
a2.set_ylabel("Puell Multiple (7-day avg)")
a2.set_xlim(d.index[0], d.index[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
