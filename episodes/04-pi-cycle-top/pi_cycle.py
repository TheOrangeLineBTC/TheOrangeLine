"""Episode 4: the Pi Cycle Top indicator.

Run it:   python episodes/04-pi-cycle-top/pi_cycle.py
It downloads free daily prices, builds the 111-day moving average and twice the
350-day moving average, finds every day the first crossed above the second,
prints the record and saves chart.png next to this file.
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

FAST, SLOW = 111, 350
SIGNAL = "#F7C948"

# 1. Get one price per day.
price = load_btc_price()

# 2. The two lines: the 111-day average, and the 350-day average times two.
ma111 = price.rolling(FAST).mean()
ma350x2 = 2 * price.rolling(SLOW).mean()

# 3. The signal: the day the 111-day crosses ABOVE the doubled line.
above = (ma111 > ma350x2)[ma350x2.notna()]
signal = above & ~above.shift(1, fill_value=True)  # the first day never counts
signals = signal[signal].index

# The same thing as one number: 1.0 or more means "fired".
ratio = (ma111 / ma350x2).dropna()

# --- A few facts -------------------------------------------------------------
today = price.index[-1]
print(f"Latest day:          {today:%Y-%m-%d}")
print(f"Price:               ${price[today]:,.0f}")
print(f"111-day average:     ${ma111[today]:,.0f}")
print(f"2 x 350-day average: ${ma350x2[today]:,.0f}")
print(f"Ratio:               {ratio.iloc[-1]:.2f}  (a signal needs 1.00)")

print(f"\nEvery signal ({len(signals)}):")
month = pd.Timedelta(days=30)
for day in signals:
    near = price[day - month: day + month]          # the high closest to the signal
    high = near.idxmax()
    gap = (day - high).days
    when = "on the day of" if gap == 0 else f"{abs(gap)} day{'s' if abs(gap) > 1 else ''} {'after' if gap > 0 else 'before'}"
    low = price[high: high + pd.Timedelta(days=365)].min()
    print(f"  {day:%Y-%m-%d}  ${price[day]:>9,.0f}   {when} the high of ${near.max():,.0f}"
          f"   lowest within a year: {low / near.max() - 1:+.0%}")

print("\nHighest ratio at the last two cycle tops:")
for start, end in [("2021-07", "2021-12"), ("2025-01", "2025-12")]:
    top = price[start:end].idxmax()
    print(f"  {top:%Y-%m-%d}  peak ${price[top]:,.0f}   ratio {ratio[top]:.2f}   (no signal)")

# --- The chart ---------------------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 6.5), dpi=160)
d = price.loc["2012":].index
ax.plot(d, price[d], color=style.PRICE, lw=0.8, alpha=0.7, label="Bitcoin price")
ax.plot(d, ma111[d], color=style.SUPPORT, lw=1.4, label="111-day moving average")
ax.plot(d, ma350x2[d], color=style.FEATURED, lw=2.0, label="2 x 350-day moving average")
ax.scatter(signals, ma350x2[signals], s=70, color=SIGNAL, zorder=5, edgecolor=style.BACKGROUND, lw=1.5, label="Pi Cycle Top signal")
ax.set_yscale("log")
ax.yaxis.set_major_locator(LogLocator(base=10))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_xlim(d[0], d[-1])
ax.legend(loc="upper left", fontsize=9)
ax.set_title("The Pi Cycle Top indicator", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, log scale. Data: Blockchain.com, to {today:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
