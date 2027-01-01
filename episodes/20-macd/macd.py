"""Episode 20: MACD (Moving Average Convergence Divergence).

Run it:   python episodes/20-macd/macd.py
It downloads daily Bitcoin prices from Bitview (no key needed), calculates the daily and weekly MACD,
prints the facts from the video, and saves chart.png next to this file.

  MACD line   = 12-day average of the price - 26-day average of the price   (exponential averages)
  signal line = 9-day average of the MACD line
  histogram   = MACD line - signal line

A bullish signal starts when the MACD closes above its signal line and ends when it closes back below.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price:   python macd.py --csv price.csv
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

API = "https://bitview.space/api/series/price_close/day1?start=0"   # one value per day, the first is 2009-01-01
CREDIT = "Data: Bitview (bitview.space), CC BY 4.0"
FAST, SLOW, SIGNAL = 12, 26, 9
FEE = 0.001                                                         # 0.1% each time you buy or sell

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price) instead of the API")
args = ap.parse_args()

# 1. Daily prices. The last value is today (still moving).
if args.csv:
    price = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")["price"]
else:
    r = requests.get(API, timeout=60)
    r.raise_for_status()
    values = r.json()["data"]
    price = pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)
price = price["2011":]


# 2. The MACD: the same few lines work on daily, weekly or hourly prices
def macd(price):
    df = pd.DataFrame({"price": price})
    df["fast"] = price.ewm(span=FAST, adjust=False).mean()
    df["slow"] = price.ewm(span=SLOW, adjust=False).mean()
    df["macd"] = df["fast"] - df["slow"]
    df["signal"] = df["macd"].ewm(span=SIGNAL, adjust=False).mean()
    df["hist"] = df["macd"] - df["signal"]
    return df


daily, weekly = macd(price), macd(price.resample("W-SUN").last())

# 3. Every completed bullish signal since 2014: from a bullish cross to the next bearish cross
above = daily["macd"] > daily["signal"]
cross = above.astype(int).diff().fillna(0)["2014":]
cross = cross[cross != 0]
signals = [(start, end, price[end] / price[start] - 1)
           for (start, kind), end in zip(cross.items(), cross.index[1:]) if kind == 1]
signals = pd.DataFrame(signals, columns=["start", "end", "change"])
wins, losses = signals.change[signals.change > 0], signals.change[signals.change <= 0]

# 4. Following every signal since 2020: hold bitcoin only while the MACD is above its signal line, one day late
hold = above.shift(1, fill_value=False)["2020":]
daily_change = price.pct_change()["2020":]
trades = hold.astype(int).diff().abs().fillna(0)
follow = (1 + daily_change.where(hold, 0) - FEE * trades).cumprod()
just_hold = (1 + daily_change).cumprod()
worst = lambda x: (x / x.cummax() - 1).min()

# 5. The facts from the video
d, w = daily.iloc[-1], weekly.iloc[-1]
print(f"Latest ({daily.index[-1]:%Y-%m-%d}): price {d.price:,.0f}, MACD {d.macd:,.0f}, signal {d.signal:,.0f}, histogram {d['hist']:+,.0f}")
print(f"Daily: {'bullish' if d.macd > d.signal else 'bearish'} since {cross.index[-1]:%Y-%m-%d}.  Weekly: {'bullish' if w.macd > w.signal else 'bearish'}")
print(f"Completed bullish signals since 2014: {len(signals)}, ended higher: {len(wins)} ({len(wins) / len(signals):.0%})")
print(f"Average gain {wins.mean():+.0%}, average loss {losses.mean():+.0%}")
later = price.shift(-30) / price - 1
print(f"Higher 30 days later: {(later[signals.start].dropna() > 0).mean():.0%} after a bullish cross, {(later['2014':].dropna() > 0).mean():.0%} from any day")
print(f"Since 2020: following {follow.iloc[-1]:.1f}x (worst fall {worst(follow):.0%}, {trades.sum():.0f} trades), "
      f"holding {just_hold.iloc[-1]:.1f}x (worst fall {worst(just_hold):.0%})")

# --- The chart: price on top, MACD below -----------------------------------------------------------
style.apply()
fig, (ax, bx) = plt.subplots(2, 1, figsize=(12, 8), dpi=160, sharex=True, height_ratios=[3, 2])
c = daily.iloc[-365:]
ax.plot(c.index, c.price, color=style.TEXT, lw=1.6)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.set_title("Bitcoin and its MACD (12, 26, 9)", loc="left", pad=24)
ax.text(0, 1.015, f"Daily, to {c.index[-1]:%b %d, %Y}. {CREDIT}", transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
bx.bar(c.index, c["hist"], width=0.8, color=["#16C784" if h > 0 else "#EA3943" for h in c["hist"]], alpha=0.7, label="Histogram")
bx.plot(c.index, c.macd, color=style.FEATURED, lw=2, label="MACD")
bx.plot(c.index, c.signal, color="#4DA3FF", lw=2, label="Signal line")
bx.axhline(0, color=style.TEXT_QUIET, lw=0.8)
bx.legend(loc="upper left", bbox_to_anchor=(0.1, 1.0), frameon=False, ncols=3)
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
