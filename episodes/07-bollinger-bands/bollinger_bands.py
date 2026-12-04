"""Episode 7: Bollinger Bands.

Run it:   python episodes/07-bollinger-bands/bollinger_bands.py
It downloads free daily prices, draws a 20-day moving average with a band two
standard deviations above and below it, prints a few facts about how Bitcoin
has behaved around the bands since 2014, and saves chart.png next to this file.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

PERIODS, K = 20, 2   # John Bollinger's defaults: 20 periods, 2 standard deviations

# 1. One price per day (the 20 periods could just as well be weeks, hours or minutes).
price = load_btc_price()

# 2. The bands.
middle = price.rolling(PERIODS).mean()
sd = price.rolling(PERIODS).std(ddof=0)          # population standard deviation, like most charting sites
upper, lower = middle + K * sd, middle - K * sd

# 3. Two readings from the bands.
bandwidth = (upper - lower) / middle             # how wide the bands are, as a share of the average
pct_b = (price - lower) / (upper - lower)        # 0 = on the lower band, 1 = on the upper band

# --- A few facts -------------------------------------------------------------
today = price.index[-1]
print(f"Latest day:     {today:%Y-%m-%d}")
print(f"Price:          ${price[today]:,.0f}")
print(f"Upper band:     ${upper[today]:,.0f}")
print(f"Middle (20-day): ${middle[today]:,.0f}")
print(f"Lower band:     ${lower[today]:,.0f}")
print(f"%B:             {pct_b[today]:.2f}    Bandwidth: {bandwidth[today]:.1%}")

s = pd.DataFrame(dict(p=price, up=upper, lo=lower, bw=bandwidth)).dropna()["2014":]
print(f"\nSince 2014: inside the bands {((s.p <= s.up) & (s.p >= s.lo)).mean():.0%} of days, "
      f"above {(s.p > s.up).mean():.0%}, below {(s.p < s.lo).mean():.0%}")
print(f"Typical bandwidth: {s.bw.median():.0%}")


def first_days(mask, gap):
    """First day of each run of True values (runs closer than `gap` days are merged)."""
    out, prev = [], None
    for t in mask[mask].index:
        if prev is None or (t - prev).days > gap:
            out.append(t)
        prev = t
    return out


month_later = price.shift(-30) / price - 1
for name, mask in [("above the upper band", s.p > s.up), ("below the lower band", s.p < s.lo)]:
    r = month_later[first_days(mask, 10)].dropna()
    print(f"After closing {name}: higher 30 days later {(r > 0).mean():.0%} of the time ({len(r)} cases)")

# Squeezes: bandwidth in its tightest 5% of days, and the biggest move in the next 30 days
print("\nSqueezes (tightest 5% of bandwidth) and the next 30 days:")
for t in first_days(s.bw < s.bw.quantile(0.05), 30):
    nxt = price[t: t + pd.Timedelta(days=30)]
    print(f"  {t:%Y-%m-%d}  bandwidth {s.bw[t]:.1%}   up to {nxt.max() / price[t] - 1:+.0%}   down to {nxt.min() / price[t] - 1:+.0%}")

# --- The chart: the last year ------------------------------------------------
style.apply()
start = today - pd.Timedelta(days=365)
d = price[start:].index
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 7.5), dpi=160, sharex=True, gridspec_kw={"height_ratios": [3, 1]})
ax.fill_between(d, lower[d], upper[d], color="#4DA3FF", alpha=0.15, lw=0)
ax.plot(d, upper[d], color="#4DA3FF", lw=1.4, label="Bollinger Bands (20, 2)")
ax.plot(d, lower[d], color="#4DA3FF", lw=1.4)
ax.plot(d, middle[d], color=style.FEATURED, lw=1.8, label="20-day average")
ax.plot(d, price[d], color=style.PRICE, lw=1.0, label="Bitcoin price")
ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}")
ax.legend(loc="upper left", fontsize=9)
ax.set_title("Bollinger Bands", loc="left", pad=24)
ax.text(0, 1.01, f"Daily. Data: Blockchain.com, to {today:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
ax2.plot(d, bandwidth[d] * 100, color="#4DA3FF", lw=1.4)
ax2.axhline(s.bw.quantile(0.05) * 100, color=style.TEXT_QUIET, lw=1, ls="--")
ax2.set_ylabel("Bandwidth %")
ax2.set_xlim(d[0], d[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
