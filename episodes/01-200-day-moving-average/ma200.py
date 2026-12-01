"""Episode 1: the 200-day moving average.

Run it:   python episodes/01-200-day-moving-average/ma200.py
It downloads free daily prices, builds the 200-day moving average,
prints a few facts and saves chart.png next to this file.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

WINDOW = 200  # days

# 1. Get one price per day.
price = load_btc_price()

# 2. The whole indicator is one line:
#    for every day, average the last 200 daily prices.
ma200 = price.rolling(WINDOW).mean()

# 3. Above the line = uptrend, below = downtrend.
df = price.to_frame().assign(ma200=ma200).dropna()
df["above"] = df["price"] > df["ma200"]

# --- A few facts -------------------------------------------------------------
today = df.iloc[-1]
gap = today["price"] / today["ma200"] - 1
print(f"Latest day:        {df.index[-1]:%Y-%m-%d}")
print(f"Price:             ${today['price']:,.0f}")
print(f"200-day average:   ${today['ma200']:,.0f}")
print(f"Price vs average:  {gap:+.1%}  ({'above' if gap > 0 else 'below'} the line)")

since_2012 = df.loc["2012":, "above"].mean()
print(f"Days above the line since 2012: {since_2012:.0%}")

crosses = df["above"].ne(df["above"].shift()).iloc[1:]
per_year = crosses.groupby(crosses.index.year).sum()
print("Times the price crossed the line, per year:")
print(per_year.to_string())

# --- The chart ---------------------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 6.75), dpi=160)
start = "2012-01-01"
d = df.loc[start:]

ax.plot(d.index, d["price"], color=style.PRICE, lw=1.1, label="Bitcoin price")
ax.plot(d.index, d["ma200"], color=style.FEATURED, lw=2.4, label="200-day moving average")
ax.fill_between(d.index, d["price"], d["ma200"], where=d["above"],
                color=style.UP, alpha=0.18, lw=0, label="Above the line (uptrend)")
ax.fill_between(d.index, d["price"], d["ma200"], where=~d["above"],
                color=style.DOWN, alpha=0.22, lw=0, label="Below the line (downtrend)")

# Log scale: every step up the axis is the price times 10.
ax.set_yscale("log")
ax.yaxis.set_major_locator(LogLocator(base=10))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
ax.set_xlim(d.index[0], d.index[-1])

ax.set_title("Bitcoin and its 200-day moving average", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, log scale. Data: Blockchain.com, to {df.index[-1]:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
ax.legend(loc="upper left", fontsize=9)

fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
