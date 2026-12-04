"""Episode 6: the logarithmic growth curve and its rainbow bands.

Run it:   python episodes/06-log-growth-curve/log_growth_curve.py
It downloads free daily prices, fits one straight line through log(price) against
log(days since Bitcoin's first block), draws bands at fixed multiples of that curve,
prints where tops and bottoms landed and saves chart.png next to this file.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

GENESIS = pd.Timestamp("2009-01-03")  # Bitcoin's first block

# 1. Daily prices, and each day's age: days since the first block.
price = load_btc_price()
days = (price.index - GENESIS).days.values.astype(float)

# 2. The fit: a straight line through log10(price) vs log10(days).
#    Back on a normal chart that line is a curve: curve = 10**a * days**b
b, a = np.polyfit(np.log10(days), np.log10(price.values), 1)
curve = pd.Series(10 ** a * days ** b, index=price.index)
ratio = price / curve                      # 1 = on the curve, 0.5 = half of it, 2 = double

# 3. The rainbow: copies of the curve at fixed multiples, each twice the one below.
BANDS = [0.25, 0.5, 1, 2, 4, 8, 16]
COLORS = ["#4F7BFF", "#2CCFB8", "#86D65A", "#F2D649", "#FF8A4C", "#FF4F7B"]

# --- A few facts -------------------------------------------------------------
today = price.index[-1]
print(f"Latest day:        {today:%Y-%m-%d}  ({days[-1]:,.0f} days since the first block)")
print(f"Fit:               curve = 10^{a:.2f} x days^{b:.2f}   (x{2 ** b:.0f} each time Bitcoin's age doubles)")
print(f"Price:             ${price[today]:,.0f}")
print(f"Curve:             ${curve[today]:,.0f}   (price = {ratio[today]:.2f}x the curve)")

print("\nCycle tops, as a multiple of the curve:")
for start, end in [("2011", "2011-12"), ("2013", "2014-01"), ("2017", "2018-01"), ("2021-04", "2021-12"), ("2024", "2026-06")]:
    t = price[start:end].idxmax()
    print(f"  {t:%Y-%m-%d}  ${price[t]:>9,.0f}   {ratio[t]:5.1f}x")

print("\nCycle lows, as a multiple of the curve:")
for start, end in [("2011-10", "2012-01"), ("2015", "2015-12"), ("2018-11", "2019-02"), ("2020-03", "2020-04"), ("2022-06", "2023-01")]:
    t = price[start:end].idxmin()
    print(f"  {t:%Y-%m-%d}  ${price[t]:>9,.0f}   {ratio[t]:5.2f}x")

print("\nHindsight check: fit only on data up to a date, then read that curve today:")
for end in ["2013-12-31", "2017-12-31", "2021-12-31"]:
    q = price[:end]
    bq, aq = np.polyfit(np.log10((q.index - GENESIS).days.values.astype(float)), np.log10(q.values), 1)
    print(f"  fit to {end[:4]}: ${10 ** aq * days[-1] ** bq:,.0f} today")

# --- The chart ---------------------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 6.5), dpi=160)
d = price.index
for k in range(len(BANDS) - 1):
    ax.fill_between(d, curve * BANDS[k], curve * BANDS[k + 1], color=COLORS[k], alpha=0.18, lw=0,
                    label=f"{BANDS[k]:g}x to {BANDS[k + 1]:g}x the curve")
ax.plot(d, price, color=style.PRICE, lw=0.8, alpha=0.9, label="Bitcoin price")
ax.plot(d, curve, color=style.FEATURED, lw=2.2, label="Log growth curve")
ax.set_yscale("log")
ax.yaxis.set_major_locator(LogLocator(base=10))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.2f}" if v < 1 else f"${v:,.0f}"))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_xlim(d[0], d[-1])
handles, labels = ax.get_legend_handles_labels()
ax.legend(handles[::-1], labels[::-1], loc="upper left", fontsize=8)
ax.set_title("The log growth curve and its rainbow bands", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, log scale. Data: Blockchain.com, to {today:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
