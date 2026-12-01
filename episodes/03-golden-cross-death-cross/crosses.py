"""Episode 3: the golden cross and the death cross.

Run it:   python episodes/03-golden-cross-death-cross/crosses.py
It downloads free daily prices, builds the 50-day and 200-day moving averages,
finds every cross since 2012, prints a scorecard and saves chart.png next to this file.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

FAST, SLOW = 50, 200
GOLD = "#F7C948"

# 1. Get one price per day.
price = load_btc_price()

# 2. Two moving averages: episode 1's 200-day, plus a faster 50-day.
ma200 = price.rolling(SLOW).mean()
ma50 = price.rolling(FAST).mean()

# 3. The cross: the day "50-day above 200-day" flips. +1 = golden, -1 = death.
above = (ma50 > ma200)[ma200.notna()].astype(int)
cross = above.diff()
crosses = cross[cross != 0].dropna().loc["2012":]

# --- A few facts -------------------------------------------------------------
today = price.index[-1]
print(f"Latest day:       {today:%Y-%m-%d}")
print(f"Price:            ${price[today]:,.0f}")
print(f"50-day average:   ${ma50[today]:,.0f}")
print(f"200-day average:  ${ma200[today]:,.0f}")
print(f"Right now:        {'50-day on top (after a golden cross)' if above.iloc[-1] else '200-day on top (after a death cross)'}")

one_year = price.shift(-365) / price - 1
print(f"\nEvery cross since 2012 ({len(crosses)}):")
for day, kind in crosses.items():
    later = one_year.get(day)
    later = "  n/a" if later != later else f"{later:+.0%}"
    print(f"  {day:%Y-%m-%d}  {'golden' if kind > 0 else 'death ':6}  ${price[day]:>9,.0f}   one year later: {later}")

golden = [d for d, k in crosses.items() if k > 0 and one_year[d] == one_year[d]]
death = [d for d, k in crosses.items() if k < 0 and one_year[d] == one_year[d]]
any_day = one_year.loc["2012":].dropna()
print(f"\nHigher a year later after a golden cross: {sum(one_year[d] > 0 for d in golden)} of {len(golden)}")
print(f"Higher a year later on any day:            {(any_day > 0).mean():.0%}")
print(f"Lower a year later after a death cross:   {sum(one_year[d] < 0 for d in death)} of {len(death)}")

# --- The chart ---------------------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 6.5), dpi=160)
d = price.loc["2012":].index
ax.plot(d, price[d], color=style.PRICE, lw=0.8, alpha=0.7, label="Bitcoin price")
ax.plot(d, ma50[d], color=style.SUPPORT, lw=1.4, label="50-day moving average")
ax.plot(d, ma200[d], color=style.FEATURED, lw=2.0, label="200-day moving average")
g = [x for x, k in crosses.items() if k > 0]
k = [x for x, k in crosses.items() if k < 0]
ax.scatter(g, ma200[g], s=60, color=GOLD, zorder=5, edgecolor=style.BACKGROUND, lw=1.5, label="Golden cross")
ax.scatter(k, ma200[k], s=60, color=style.DOWN, zorder=5, edgecolor=style.BACKGROUND, lw=1.5, label="Death cross")
ax.set_yscale("log")
ax.yaxis.set_major_locator(LogLocator(base=10))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_xlim(d[0], d[-1])
ax.legend(loc="upper left", fontsize=9)
ax.set_title("Bitcoin's golden crosses and death crosses", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, log scale. Data: Blockchain.com, to {today:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
