"""Episode 2: the Mayer Multiple.

Run it:   python episodes/02-mayer-multiple/mayer.py
It downloads free daily prices, builds the 200-day moving average and the
Mayer Multiple (price divided by that average), prints a few facts and saves
chart.png next to this file.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, LogLocator, NullFormatter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

WINDOW = 200   # days in the moving average
HIGH = 2.4     # the level Trace Mayer pointed to
LOW = 0.8      # a "deep discount" level used in the video

# 1. Get one price per day.
price = load_btc_price()

# 2. Episode 1: the 200-day moving average.
ma200 = price.rolling(WINDOW).mean()

# 3. Episode 2: one more line. Today's price divided by its average.
mayer = (price / ma200).dropna()

# --- A few facts -------------------------------------------------------------
today = mayer.index[-1]
print(f"Latest day:        {today:%Y-%m-%d}")
print(f"Price:             ${price[today]:,.0f}")
print(f"200-day average:   ${ma200[today]:,.0f}")
print(f"Mayer Multiple:    {mayer[today]:.2f}")

since = mayer.loc["2012":]
print(f"Median since 2012: {since.median():.2f}")
print(f"Days below 1:      {(since < 1).mean():.0%}")
print(f"Days below {LOW}:    {(since < LOW).mean():.0%}")
print(f"Days above {HIGH}:    {(since > HIGH).mean():.1%}")
print(f"Days lower than today: {(since < mayer[today]).mean():.0%}")

print("Highest reading in each bull market:")
for label, a, b in [("2013", "2013", "2013"), ("2017", "2017", "2017"),
                    ("2021", "2021", "2021"), ("2024-25", "2024", "2025")]:
    x = mayer[a:b]
    print(f"  {label}: {x.max():.2f} on {x.idxmax():%Y-%m-%d}")

# --- The chart ---------------------------------------------------------------
style.apply()
fig, (top, bot) = plt.subplots(2, 1, figsize=(12, 8), dpi=160, sharex=True,
                               gridspec_kw={"height_ratios": [1.1, 1]})
d = mayer.index[mayer.index >= "2012-01-01"]

top.plot(d, price[d], color=style.PRICE, lw=1.0, label="Bitcoin price")
top.plot(d, ma200[d], color=style.FEATURED, lw=2.2, label="200-day moving average")
top.set_yscale("log")
top.yaxis.set_major_locator(LogLocator(base=10))
top.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
top.yaxis.set_minor_formatter(NullFormatter())
top.legend(loc="upper left", fontsize=9)
top.set_title("Bitcoin and the Mayer Multiple", loc="left", pad=24)
top.text(0, 1.01, f"Daily, log scales. Data: Blockchain.com, to {today:%b %d, %Y}",
         transform=top.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")

m = mayer[d]
bot.plot(d, m, color=style.UP, lw=1.0, label="Mayer Multiple (price ÷ 200-day average)")
bot.axhline(1, color=style.FEATURED, lw=1.6, label="1 = on the average")
bot.axhline(HIGH, color=style.DOWN, lw=1.2, ls="--", label=f"{HIGH}: high level")
bot.axhline(LOW, color=style.SUPPORT, lw=1.2, ls="--", label=f"{LOW}: low level")
bot.fill_between(d, m, HIGH, where=m > HIGH, color=style.DOWN, alpha=0.3, lw=0)
bot.fill_between(d, m, LOW, where=m < LOW, color=style.SUPPORT, alpha=0.3, lw=0)
bot.set_yscale("log")
bot.yaxis.set_major_locator(FixedLocator([0.5, 0.8, 1, 2, 2.4, 4, 8]))
bot.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}×"))
bot.yaxis.set_minor_formatter(NullFormatter())
bot.legend(loc="upper right", fontsize=9)
bot.set_xlim(d[0], d[-1])

fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
