"""Episode 8: The Relative Strength Index (RSI).

Run it:   python episodes/08-relative-strength-index/rsi.py
It downloads free daily prices, computes the standard 14-day RSI (J. Welles Wilder Jr., 1978),
prints a few facts about how Bitcoin has behaved above 70 and below 30 since 2014,
and saves chart.png next to this file.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

PERIODS, HIGH, LOW = 14, 70, 30   # Wilder's defaults

# 1. One price per day (the 14 periods could just as well be weeks, hours or minutes).
price = load_btc_price()

# 2. Split each day's change into a gain and a loss.
change = price.diff()
gain = change.clip(lower=0)
loss = (-change).clip(lower=0)

# 3. Wilder's smoothed averages: older days fade out gradually (alpha = 1/14).
avg_gain = gain.ewm(alpha=1 / PERIODS, adjust=False).mean()
avg_loss = loss.ewm(alpha=1 / PERIODS, adjust=False).mean()

# 4. Relative strength, squeezed onto a 0-100 scale.
rs = avg_gain / avg_loss
rsi = (100 - 100 / (1 + rs)).iloc[PERIODS:]

# --- The worked example from the video: plain averages of the last 14 changes -------------
last14 = change.iloc[-PERIODS:]
g, l = last14.clip(lower=0).mean(), (-last14).clip(lower=0).mean()
today = rsi.index[-1]
print(f"Latest day:   {today:%Y-%m-%d}    Price: ${price[today]:,.0f}")
print(f"Last 14 days: {(last14 > 0).sum()} up, {(last14 < 0).sum()} down")
print(f"Average gain ${g:,.0f}/day, average loss ${l:,.0f}/day, RS = {g / l:.2f}, "
      f"simple RSI = {100 - 100 / (1 + g / l):.0f}")
print(f"Standard (smoothed) RSI: {rsi[today]:.1f}")

# --- A few facts since 2014 ---------------------------------------------------------------
s = rsi["2014":]
print(f"\nSince 2014: above {HIGH} on {(s > HIGH).mean():.0%} of days, below {LOW} on {(s < LOW).mean():.0%}")


def first_days(mask, gap=10):
    """First day of each run of True values (runs closer than `gap` days are merged)."""
    out, prev = [], None
    for t in mask[mask].index:
        if prev is None or (t - prev).days > gap:
            out.append(t)
        prev = t
    return out


month_later = price.shift(-30) / price - 1
for name, mask in [(f"crossed above {HIGH}", s > HIGH), (f"crossed below {LOW}", s < LOW)]:
    r = month_later[first_days(mask)].dropna()
    print(f"After the RSI {name}: higher 30 days later {(r > 0).mean():.0%} of the time ({len(r)} cases)")


def longest_runs(mask, n=3):
    groups = (mask != mask.shift()).cumsum()
    runs = [(len(x), x.index[0], x.index[-1]) for _, x in mask.groupby(groups) if x.iloc[0]]
    return sorted(runs, reverse=True)[:n]


for label, mask in [(f"above {HIGH}", s > HIGH), (f"below {LOW}", s < LOW)]:
    print(f"Longest stretches {label}:")
    for days, a, b in longest_runs(mask):
        print(f"  {days:3d} days  {a:%Y-%m-%d} to {b:%Y-%m-%d}")

# --- The chart: the last year --------------------------------------------------------------
style.apply()
start = today - pd.Timedelta(days=365)
d = rsi[start:].index
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 7.5), dpi=160, sharex=True, gridspec_kw={"height_ratios": [3, 2]})
ax.plot(d, price[d], color=style.PRICE, lw=1.2, label="Bitcoin price")
ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}")
ax.legend(loc="upper left", fontsize=9)
ax.set_title("Relative Strength Index (14)", loc="left", pad=24)
ax.text(0, 1.01, f"Daily. Data: Blockchain.com, to {today:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
ax2.axhspan(HIGH, 100, color="#2CCFB8", alpha=0.12, lw=0)
ax2.axhspan(0, LOW, color="#FF5C7A", alpha=0.12, lw=0)
ax2.axhline(HIGH, color="#2CCFB8", lw=1, ls="--")
ax2.axhline(LOW, color="#FF5C7A", lw=1, ls="--")
ax2.plot(d, rsi[d], color="#4DA3FF", lw=1.4)
ax2.set_ylim(0, 100)
ax2.set_ylabel("RSI")
ax2.set_xlim(d[0], d[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
