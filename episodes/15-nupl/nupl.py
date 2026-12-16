"""Episode 15: Bitcoin's NUPL (Net Unrealized Profit and Loss).

Run it:   python episodes/15-nupl/nupl.py
It downloads Bitcoin's daily price, realized price and the long-term / short-term holder NUPL from Bitview
(free, no key), prints a few facts from the video, and saves chart.png next to this file.

NUPL = (market cap - realized cap) / market cap = 1 - realized price / price.
The realized cap values every coin at the price on the day it last moved (see Episode 10), so the difference
is the market's net paper profit (or loss), and NUPL shows it as a share of Bitcoin's total value.
Long-term holders = coins unmoved for 155+ days; short-term holders = everything newer.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,realized_price,price:   python nupl.py --csv bitview.csv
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
# zones (standard names), read as valuation: green = below the cost basis, red = euphoria
ZONES = [(-9, 0, "#16C784", "Capitulation"), (0, 0.25, "#A3D93F", "Hope / Fear"), (0.25, 0.5, "#F2C94C", "Optimism / Anxiety"),
         (0.5, 0.75, "#F08A24", "Belief / Denial"), (0.75, 9, "#EA3943", "Euphoria / Greed")]


def bitview(series):
    values = requests.get(API.format(series), timeout=60).json()["data"]
    return pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)


ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,realized_price,price) instead of the API")
args = ap.parse_args()

# 1. Daily price and realized price. The last value is today (still moving).
if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
    holders = None
else:
    df = pd.DataFrame({"realized_price": bitview("realized_price"), "price": bitview("price_close")})
    holders = pd.DataFrame({"lth": bitview("lth_nupl"), "sth": bitview("sth_nupl")})
df = df.dropna()
df = df[(df > 0).all(axis=1)]["2012-01-01":]
df["nupl"] = 1 - df.realized_price / df.price
today, now = df.index[-1], df.iloc[-1]
print(f"{today:%Y-%m-%d}   price {now.price:,.0f}   realized price {now.realized_price:,.0f}   NUPL {now.nupl:.2f}")

# 2. Share of days in each zone since 2012
print("\nShare of days in each zone:")
for lo, hi, _, name in ZONES:
    print(f"  {name:>18s}  {((df.nupl > lo) & (df.nupl <= hi)).mean():4.0%}")

# 3. Lowest and highest reading of each cycle
print("\nCycle lows and highs:")
for a, b in [("2014-06", "2015-12"), ("2018-06", "2019-06"), ("2020-02", "2020-05"), ("2022", "2023-03")]:
    t = df.nupl[a:b].idxmin()
    print(f"  low   {t:%Y-%m-%d}   {df.nupl[t]:+.2f}   price {df.price[t]:,.0f}")
for a, b in [("2013", "2014-01"), ("2017-06", "2018-01"), ("2021", "2021-12"), ("2024", "2024-12"), ("2025", "2025-12")]:
    t = df.nupl[a:b].idxmax()
    print(f"  high  {t:%Y-%m-%d}   {df.nupl[t]:+.2f}   price {df.price[t]:,.0f}")
print(f"  Last day in Euphoria (above 0.75): {df[df.nupl > 0.75].index.max():%Y-%m-%d}")

# 4. What came next: the price a year later, from every day in a zone
year_later = df.price.shift(-365) / df.price - 1
for name, mask in (("below 0", df.nupl < 0), ("above 0.75", df.nupl > 0.75)):
    x = year_later[mask].dropna()
    print(f"\nFrom days {name}: higher a year later {(x > 0).mean():.0%} of the time, median {x.median():+.0%} ({len(x)} days)")

# 5. Long-term vs. short-term holders
if holders is not None:
    h = holders.dropna()["2012-01-01":]
    print(f"\nToday: long-term holder NUPL {h.lth.iloc[-1]:+.2f}, short-term holder NUPL {h.sth.iloc[-1]:+.2f}")
    below = h.lth < 0
    starts = h.index[below & ~below.shift(fill_value=False)]
    print("Days long-term holders went below 0 (start of each stretch):", ", ".join(f"{t:%Y-%m-%d}" for t in starts))

# --- The chart: price on top, NUPL below with its zones ----------------------------------------
style.apply()
rows = 3 if holders is not None else 2
fig, axes = plt.subplots(rows, 1, figsize=(12, 4 + 3 * rows), dpi=160, sharex=True,
                         gridspec_kw={"height_ratios": [1, 1.2, 1][:rows]})
a1, a2 = axes[0], axes[1]
d = df
a1.plot(d.index, d.price, color=style.PRICE, lw=0.9, label="Price")
a1.plot(d.index, d.realized_price, color=style.FEATURED, lw=2, label="Realized price")
a1.set_yscale("log")
a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
a1.legend(loc="upper left", frameon=False)
a1.set_title("Bitcoin: NUPL (1 - realized price / price)", loc="left", pad=24)
a1.text(0, 1.01, f"Daily, to {today:%b %d, %Y}. {CREDIT}", transform=a1.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
lo_y, hi_y = -0.85, 1.0
for lo, hi, color, name in ZONES:
    a2.axhspan(max(lo, lo_y), min(hi, hi_y), color=color, alpha=0.12, lw=0)
    a2.text(1.005, (max(lo, lo_y) + min(hi, hi_y)) / 2, name, transform=a2.get_yaxis_transform(), color=color, fontsize=8, va="center")
for lo, hi, color, _ in ZONES:   # the line, coloured by zone
    m = d.nupl.where((d.nupl > lo) & (d.nupl <= hi) | (d.nupl.shift() > lo) & (d.nupl.shift() <= hi))
    a2.plot(d.index, m, color=color, lw=1.1)
a2.axhline(0, color=style.TEXT_QUIET, lw=1)
a2.set_ylim(lo_y, hi_y)
a2.set_ylabel("NUPL")
if holders is not None:
    a3 = axes[2]
    a3.plot(h.index, h.lth, color=style.FEATURED, lw=1.2, label="Long-term holders")
    a3.plot(h.index, h.sth, color="#5AB0F0", lw=1.0, label="Short-term holders")
    a3.axhline(0, color=style.TEXT_QUIET, lw=1)
    a3.set_ylim(-1, 1)
    a3.set_ylabel("Holder NUPL")
    a3.legend(loc="lower left", frameon=False)
axes[-1].set_xlim(d.index[0], d.index[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
