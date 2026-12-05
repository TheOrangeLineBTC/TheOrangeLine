"""Episode 9: The Crypto Fear & Greed Index.

Run it:   python episodes/09-fear-and-greed-index/fear_and_greed.py
It downloads the full history of the Crypto Fear & Greed Index from Alternative.me (free, no key),
plus free daily Bitcoin prices, prints a few facts from the video, and saves chart.png next to this file.

The index itself can't be recalculated: Alternative.me lists its inputs and weights but not the
exact scoring. So this script reads their published values.
Data terms: credit "Source: alternative.me" next to the data wherever you show it.

Offline? Pass a CSV with columns date,value:   python fear_and_greed.py --csv fng.csv
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style
from common.data import load_btc_price

API = "https://api.alternative.me/fng/?limit=0&format=json"
# The five zones, as Alternative.me labels them (colours lean on the familiar red-to-green scale)
ZONES = [(0, 25, "Extreme fear", "#EA3943"), (26, 46, "Fear", "#F08A24"), (47, 54, "Neutral", "#F2C94C"),
         (55, 75, "Greed", "#A3D93F"), (76, 100, "Extreme greed", "#16C784")]

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,value) instead of the API")
args = ap.parse_args()

# 1. The index: one value per day since February 2018.
if args.csv:
    fng = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")["value"]
else:
    rows = requests.get(API, timeout=30).json()["data"]
    fng = pd.Series({pd.to_datetime(int(r["timestamp"]), unit="s").normalize(): int(r["value"]) for r in rows})
fng = fng.sort_index().astype(float)

# 2. Bitcoin's price, and the price relative to its own 90-day average.
price = load_btc_price()
vs90 = (price / price.rolling(90).mean()).reindex(fng.index)

today = fng.index[-1]
print(f"Latest day: {today:%Y-%m-%d}    Index: {fng[today]:.0f}")
print(f"Days with a lower reading since {fng.index[0]:%b %Y}: {(fng[:-1] < fng[today]).sum()}")
for lo, hi, name, _ in ZONES:
    print(f"  {name:14s} ({lo:3d}-{hi:3d}): {((fng >= lo) & (fng <= hi)).mean():.0%} of days")

# 3. How closely does it follow the price?
both = pd.DataFrame({"fng": fng, "vs90": vs90}).dropna()
print(f"\nCorrelation with price / 90-day average: {both.fng.corr(both.vs90):.2f}  (1 = perfect lockstep)")


# 4. What happened three months after the index first dropped into extreme fear?
def first_days(mask, gap=30):
    """First day of each run of True values (runs closer than `gap` days are merged)."""
    out, prev = [], None
    for t in mask[mask].index:
        if prev is None or (t - prev).days > gap:
            out.append(t)
        prev = t
    return out


def later(t, days):
    t2 = t + pd.Timedelta(days=days)
    return price[t2] / price[t] - 1 if t2 in price.index and t in price.index else np.nan


for name, mask in [("the first drop into extreme fear (25 or lower)", fng <= 25), ("the first reading of 10 or lower", fng <= 10)]:
    r = pd.Series([later(t, 90) for t in first_days(mask)]).dropna()
    print(f"After {name}: higher 3 months later {(r > 0).sum()} of {len(r)} times")
anyday = pd.Series([later(t, 90) for t in fng.index]).dropna()
print(f"Any day: higher 3 months later {(anyday > 0).mean():.0%} of the time")

# --- The chart: the full history, with the price against its 90-day average above it --------
style.apply()
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 7.5), dpi=160, sharex=True, gridspec_kw={"height_ratios": [2, 3]})
ax.axhline(1, color=style.TEXT_QUIET, lw=1)
ax.plot(vs90.index, vs90.rolling(21, center=True).mean(), color=style.PRICE, lw=1.2)
ax.set_yscale("log")
ax.set_yticks([0.5, 1, 2], ["-50%", "90-day avg", "+100%"])
ax.minorticks_off()
ax.set_title("Crypto Fear & Greed Index", loc="left", pad=24)
ax.text(0, 1.01, f"Top: Bitcoin's price vs. its 90-day average. Bottom: the index. 21-day averages. "
        f"Source: alternative.me, Blockchain.com, to {today:%b %d, %Y}",
        transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
for lo, hi, name, col in ZONES:
    ax2.axhspan(lo - (0 if lo == 0 else 0.5), hi + (0 if hi == 100 else 0.5), color=col, alpha=0.12, lw=0)
sm = fng.rolling(21, center=True, min_periods=1).mean()
points = plt.matplotlib.dates.date2num(sm.index)
from matplotlib.collections import LineCollection
segs = np.stack([np.column_stack([points[:-1], sm.values[:-1]]), np.column_stack([points[1:], sm.values[1:]])], axis=1)
cmap = plt.matplotlib.colors.LinearSegmentedColormap.from_list("fg", [(0, "#EA3943"), (0.2, "#EA3943"), (0.36, "#F08A24"), (0.505, "#F2C94C"), (0.65, "#A3D93F"), (0.82, "#16C784"), (1, "#16C784")])
lc = LineCollection(segs, cmap=cmap, norm=plt.Normalize(0, 100), lw=1.6)
lc.set_array((sm.values[:-1] + sm.values[1:]) / 2)
ax2.add_collection(lc)
ax2.set_ylim(0, 100)
ax2.set_ylabel("Fear & Greed")
ax2.set_xlim(fng.index[0], fng.index[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
