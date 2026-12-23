"""Episode 17: Bitcoin's Halving cycle.

Run it:   python episodes/17-halving-cycle/halving_cycle.py
It downloads Bitcoin's daily price from Bitview (free, no key), lines up the four cycles on their halving day,
prints the facts from the video, and saves chart.png next to this file.

  cycle day = days since the halving
  multiple  = price / closing price on the halving day (2 = doubled since the halving)

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price:   python halving_cycle.py --csv price.csv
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

API = "https://bitview.space/api/series/price_close/day1"   # one value per day, the first is 2009-01-01
CREDIT = "Data: Bitview (bitview.space), CC BY 4.0"
# Halving date (UTC), then the first and last date to search for the low before it and the high after it
CYCLES = [("2012-11-28", "2011-07-01", "2015-01-01"), ("2016-07-09", "2013-12-05", "2018-12-01"),
          ("2020-05-11", "2017-12-17", "2022-10-01"), ("2024-04-20", "2021-11-10", None)]
COLORS = ["#A78BFA", "#5AB0F0", "#2CCFB8", style.FEATURED]

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price) instead of the API")
args = ap.parse_args()

# 1. Daily price. The last value is today (still moving).
if args.csv:
    price = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date").price
else:
    values = requests.get(API, timeout=60).json()["data"]
    price = pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)
price = price[price > 0].dropna()
today = price.index[-1]
halvings = [pd.Timestamp(c[0]) for c in CYCLES]
day_now = (today - halvings[-1]).days
print(f"{today:%Y-%m-%d}   price {price.iloc[-1]:,.0f}   day {day_now} after the last halving\n")

# 2. The calendar and the payoff of each cycle
for (_, low_from, high_to), h in zip(CYCLES, halvings):
    high, low = price[h:high_to].idxmax(), price[low_from:h].idxmin()
    print(f"Halving {h:%Y-%m-%d} at {price[h]:,.2f}: low {(h - low).days} days before, high {(high - h).days} days after "
          f"({price[high] / price[h]:.1f}x); a year later {price[h + pd.Timedelta(days=365)] / price[h]:.2f}x; "
          f"day {day_now}: {price[h + pd.Timedelta(days=day_now)] / price[h]:.2f}x")

# 3. How special is "higher a year later"? Compare with every day.
year_later = (price.shift(-365) / price - 1).dropna()
up = (year_later > 0).mean()
print(f"\nAny day: higher a year later {up:.0%} of the time, so four in a row by luck is about {up ** 4:.0%}")

# --- The chart: four cycles on one calendar -------------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 7), dpi=160)
ends = halvings[1:] + [today + pd.Timedelta(days=1)]
for h, end, color in zip(halvings, ends, COLORS):
    s = price[h:end - pd.Timedelta(days=1)] / price[h]
    ax.plot((s.index - h).days, s, color=color, lw=1.4, label=f"{h.year} halving")
ax.axhline(1, color=style.TEXT_QUIET, lw=1)
ax.axvline(day_now, color=style.TEXT_QUIET, lw=1, ls="--")
ax.set_yscale("log")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}x"))
ax.set_xlabel("Days since the halving")
ax.set_title("Bitcoin: price compared with the halving day", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, to {today:%b %d, %Y}. {CREDIT}", transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
ax.set_ylim(top=250)  # room for the legend above the lines
ax.legend(loc="upper left", ncol=4, frameon=False)
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
