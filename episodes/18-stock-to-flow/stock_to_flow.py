"""Episode 18: Bitcoin Stock-to-Flow.

Run it:   python episodes/18-stock-to-flow/stock_to_flow.py
It downloads Bitcoin's daily price and supply from Bitview (free, no key), calculates the model price,
prints the facts from the video, and saves chart.png next to this file.

  stock-to-flow      = (coins that exist - 1 million) / coins added in the last 365 days
  model market value = exp(14.6) * stock-to-flow ^ 3.3
  model price        = model market value / coins that exist

The formula, and leaving out the first million coins as an allowance for lost coins, come from PlanB's article
"Modeling Bitcoin's Value with Scarcity" (March 22, 2019). Other sites measure the flow over a different number
of days, so their model line can differ a little, mostly in the year after a halving.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price,supply:   python stock_to_flow.py --csv bitcoin.csv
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

API = "https://bitview.space/api/series/{}/day1"   # one value per day, the first is 2009-01-01
CREDIT = "Data: Bitview (bitview.space), CC BY 4.0. Model: PlanB (2019)"
A, B, LEFT_OUT = 14.6, 3.3, 1_000_000

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price,supply) instead of the API")
args = ap.parse_args()

# 1. Daily price and supply. The last value is today (still moving).
if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
else:
    def series(name):
        r = requests.get(API.format(name), timeout=60)
        r.raise_for_status()
        values = r.json()["data"]
        return pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)
    df = pd.DataFrame({"price": series("price_close"), "supply": series("circulating_supply")})

# 2. The model
flow = df.supply - df.supply.shift(365)
df["sf"] = (df.supply - LEFT_OUT) / flow
df.loc[df.index[-1], "sf"] = df.sf.iloc[-2]   # today isn't over, so its flow would be too small: use the last full day
df["model"] = np.exp(A) * df.sf ** B / df.supply
df = df[(df.price > 0) & (df.index >= "2011-09-01")].dropna()

# 3. The facts from the video
for label, day in (("Before the 2020 halving", "2020-05-10"), ("Before the 2024 halving", "2024-04-19"), ("Latest", df.index[-1])):
    r = df.loc[day]
    print(f"{label} ({pd.Timestamp(day):%Y-%m-%d}): stock-to-flow {r.sf:.0f}, model {r.model:,.0f}, price {r.price:,.0f} ({r.price / r.model:.0%} of the model)")
first, second = df.price["2020-05-11":"2024-04-19"], df.price["2024-04-20":]
print(f"2020 to 2024: forecast 55,000, average price {first.mean():,.0f}, highest close {first.max():,.0f}")
print(f"2024 to 2028: forecast average 500,000, average so far {second.mean():,.0f}, highest close {second.max():,.0f}")
print(f"Last close above the model: {df.index[df.price > df.model][-1]:%Y-%m-%d}")

# --- The chart: the model against the price -------------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 7), dpi=160)
ax.plot(df.index, df.price, color=style.TEXT, lw=1.2, label="Bitcoin price")
ax.plot(df.index, df.model, color=style.FEATURED, lw=2.2, label="Stock-to-flow model price")
ax.set_yscale("log")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.set_title("Bitcoin: the stock-to-flow model against the price", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, to {df.index[-1]:%b %d, %Y}. {CREDIT}", transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
ax.legend(loc="upper left", frameon=False)
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
