"""Episode 14: Bitcoin's Hash Ribbons.

Run it:   python episodes/14-hash-ribbons/hash_ribbons.py
It downloads Bitcoin's daily hash rate and price from Bitview (no key needed), prints the facts from the
video, and saves chart.png next to this file.

Hash Ribbons (Charles Edwards, Capriole Investments, 2019):
  capitulation = the hash rate's 30-day average is below its 60-day average (miners switching machines off)
  recovery     = the 30-day average crosses back above the 60-day average
  buy signal   = the first day of a recovery on which the price's 10-day average is above its 20-day average
Like the video, we ignore capitulations shorter than 7 days.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price,hash_rate (H/s):   python hash_ribbons.py --csv bitview.csv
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

API = "https://bitview.space/api/series/{}/day1"   # one value per day, the first is 2009-01-01
CREDIT = "Data: Bitview (bitview.space), CC BY 4.0"
MIN_CAP = 7
RED, GREEN = "#EA3943", "#16C784"

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price,hash_rate) instead of the API")
args = ap.parse_args()

# 1. Two daily series. The last value is today (still moving).
if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
else:
    cols = {}
    for col, series in (("price", "price_close"), ("hash_rate", "hashrate")):
        values = requests.get(API.format(series), timeout=60).json()["data"]
        cols[col] = pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)
    df = pd.DataFrame(cols)
df = df[["price", "hash_rate"]]
df = df[df.index >= "2010-08-01"].where(lambda x: x > 0).asfreq("D").interpolate()
df["eh"] = df.hash_rate / 1e18                    # exahashes per second
df["m30"] = df.eh.rolling(30).mean()
df["m60"] = df.eh.rolling(60).mean()
df["p10"] = df.price.rolling(10).mean()
df["p20"] = df.price.rolling(20).mean()
df = df.dropna()
today, now = df.index[-1], df.iloc[-1]
print(f"{today:%Y-%m-%d}   price ${now.price:,.0f}   hash rate 30-day {now.m30:,.0f} EH/s   60-day {now.m60:,.0f} EH/s   "
      f"gap {now.m30 / now.m60 - 1:+.1%}")

# 2. Capitulations: runs of days with the 30-day average below the 60-day average
cap = df.m30 < df.m60
runs = []
for _, s in df[cap].groupby((cap != cap.shift()).cumsum()[cap]):
    if len(s) >= MIN_CAP or s.index[-1] == today:
        runs.append((s.index[0], s.index[-1]))
print(f"\nCapitulations of {MIN_CAP}+ days: {len(runs)}   share of all days in capitulation: {cap.mean():.0%}")
print(f"Days in capitulation in {today.year}: {cap[str(today.year)].sum()} of {len(cap[str(today.year)])}")

# 3. Buy signals: after each capitulation, the first day with the 30-day above the 60-day and price 10-day > 20-day
signals = []
for a, b in runs:
    if b == today:
        continue
    after = df[b + pd.Timedelta(days=1):]
    stop = after.index[after.m30 < after.m60]
    win = after[: stop[0] - pd.Timedelta(days=1)] if len(stop) else after
    hit = win.index[win.p10 > win.p20]
    if len(hit):
        signals.append(hit[0])

print("\nBuy signals (price change 90 days and a year later):")
for t in signals:
    f = lambda n: (f"{df.price[t + pd.Timedelta(days=n)] / df.price[t] - 1:+6.0%}"
                   if t + pd.Timedelta(days=n) <= today else "   n/a")
    print(f"  {t:%Y-%m-%d}   ${df.price[t]:>9,.0f}   90d {f(90)}   1y {f(365)}")

# --- The chart: price with the signals on top (log), hash rate ribbons below with capitulations (log) ----
style.apply()
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 8), dpi=160, sharex=True, gridspec_kw={"height_ratios": [1, 1.1]})
d = df["2011-06":]
a1.plot(d.index, d.price, color=style.PRICE, lw=0.9, label="Price")
for t in signals:
    later = df.price.get(t + pd.Timedelta(days=365), df.price.get(t + pd.Timedelta(days=90), now.price))
    a1.scatter([t], [df.price[t]], s=28, zorder=3, color=GREEN if later > df.price[t] else RED)
a1.set_yscale("log")
a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
a1.legend(loc="upper left", frameon=False)
a1.set_title("Bitcoin: Hash Ribbons", loc="left", pad=24)
a1.text(0, 1.01, f"Daily, to {today:%b %d, %Y}. Dots: buy signals. {CREDIT}", transform=a1.transAxes,
        color=style.TEXT_QUIET, fontsize=9, va="bottom")
for a, b in runs:
    a2.axvspan(max(a, d.index[0]), b, color=RED, alpha=0.25, lw=0)
a2.plot(d.index, d.m60, color="#4DA3FF", lw=1.1, label="60-day average")
a2.plot(d.index, d.m30, color="#F7931A", lw=1.1, label="30-day average")
a2.set_yscale("log")
a2.set_ylabel("Hash rate (EH/s)")
a2.legend(loc="upper left", frameon=False)
a2.set_xlim(d.index[0], d.index[-1])
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
