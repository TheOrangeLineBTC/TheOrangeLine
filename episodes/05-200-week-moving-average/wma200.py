"""Episode 5: the 200-week moving average.

Run it:   python episodes/05-200-week-moving-average/wma200.py
It downloads free daily prices, takes one closing price per week (Sunday),
averages the last 200 of them, prints how the price has behaved around that
line and saves chart.png next to this file.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

# 1. Get one price per day, then one closing price per week (the Sunday price).
price = load_btc_price()
weekly = price.resample("W-SUN").last()

# 2. The 200-week moving average: the average of the last 200 weekly closes.
wma200 = weekly.rolling(200).mean()

# For daily use, count the unfinished current week with today's price
# (the way TradingView draws it): the last 199 finished weeks + today, / 200.
prev199 = weekly.rolling(199).sum().shift(1)
line = ((prev199.reindex(price.index, method="bfill") + price) / 200).dropna()
gap = price[line.index] / line - 1          # how far the price is above (+) or below (-) the line

# --- A few facts -------------------------------------------------------------
today = price.index[-1]
print(f"Latest day:           {today:%Y-%m-%d}")
print(f"Price:                ${price[today]:,.0f}")
print(f"200-week average:     ${line[today]:,.0f}   ({gap[today]:+.0%} vs the line)")
falls = (wma200.diff() < 0).sum()
print(f"Weeks the line fell:  {falls} (since {wma200.first_valid_index():%b %Y})")
print(f"Days closed below:    {(gap < 0).mean():.1%} of all days")

print("\nMajor lows vs the line:")
for start, end in [("2015-01", "2015-12"), ("2018-11", "2019-02"), ("2020-03", "2020-04"), ("2022-06", "2023-01")]:
    low = price[start:end].idxmin()
    print(f"  {low:%Y-%m-%d}  ${price[low]:>8,.0f}   {gap[low]:+.0%}")

print("\nWidest gap above the line, per cycle:")
for start, end in [("2017", "2018-01"), ("2021", "2021-12"), ("2024", "2025-12")]:
    top = gap[start:end].idxmax()
    print(f"  {top:%Y-%m-%d}  price {1 + gap[top]:.1f}x the line")

year_later = (price.shift(-365) / price - 1)[line.index].dropna()
below = year_later[gap[year_later.index] < 0]
print(f"\nHigher a year later: {(below > 0).mean():.0%} of days below the line "
      f"(median {below.median():+.0%}), vs {(year_later > 0).mean():.0%} of all days")

# --- The chart ---------------------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 6.5), dpi=160)
d = line.index
ax.plot(d, price[d], color=style.PRICE, lw=0.8, alpha=0.8, label="Bitcoin price")
ax.plot(d, line, color=style.FEATURED, lw=2.2, label="200-week moving average")
ax.fill_between(d, price[d], line, where=price[d] < line, color="#FF5C7A", alpha=0.35, lw=0, label="Below the line")
ax.set_yscale("log")
ax.yaxis.set_major_locator(LogLocator(base=10))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_xlim(d[0], d[-1])
ax.legend(loc="upper left", fontsize=9)
ax.set_title("The 200-week moving average", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, log scale. Data: Blockchain.com, to {today:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
