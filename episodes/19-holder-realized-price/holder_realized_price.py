"""Episode 19: Long-Term vs Short-Term Holder Realized Price.

Run it:   python episodes/19-holder-realized-price/holder_realized_price.py
It downloads daily data from Bitview (no key needed), calculates what long-term and short-term holders paid on average,
prints the facts from the video, and saves chart.png next to this file.

  realized price of a group = what its coins were worth when each one last moved, added up / the number of coins

Long-term holders = coins that haven't moved for 155 days or more; short-term holders = everything newer.
Bitview splits the groups at 150 days, so step 2 moves the coins aged 150 to 155 days into the short-term group:
  coins      = how many coins turned 150 days old on each of the last 5 days
  their cost = the price on the day they last moved, 150 days before that
This is a close estimate: it ignores the few of those coins that moved again within the 5 days.

Data terms: Bitview's data is CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

Offline? Pass a CSV with columns date,price,lth,sth:   python holder_realized_price.py --csv holders.csv
"""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # so "common" can be imported
from common import style

API = "https://bitview.space/api/series/{}/day1?start=0"   # one value per day, the first is 2009-01-01
CREDIT = "Data: Bitview (bitview.space), CC BY 4.0. 155-day split: The Orange Line"

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="use a saved copy (date,price,lth,sth) instead of the API")
args = ap.parse_args()

if args.csv:
    df = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
else:
    # 1. Daily data. The last value is today (still moving).
    def series(name):
        r = requests.get(API.format(name), timeout=60)
        r.raise_for_status()
        values = r.json()["data"]
        return pd.Series(values, index=pd.date_range("2009-01-01", periods=len(values)), dtype=float)

    price = series("price_close")
    lth, sth = series("lth_realized_price"), series("sth_realized_price")          # Bitview's 150-day split
    lth_coins, sth_coins = series("lth_supply"), series("sth_supply")
    turned_150 = series("age_4m_to_5m_aged_out_supply")                            # coins turning 150 days old each day

    # 2. Move the coins aged 150 to 155 days to the short-term group
    average_price_that_day = (price + price.shift(1)) / 2
    cost = turned_150 * average_price_that_day.shift(150)
    coins5, cost5 = turned_150.rolling(5).sum(), cost.rolling(5).sum()
    now = datetime.now(timezone.utc)
    left = 1 - (now.hour * 60 + now.minute) / 1440                                 # the part of today that hasn't happened yet
    coins5.iloc[-1] += left * turned_150.iloc[-6]
    cost5.iloc[-1] += left * cost.iloc[-6]
    df = pd.DataFrame({
        "price": price,
        "lth": (lth * lth_coins - cost5) / (lth_coins - coins5),
        "sth": (sth * sth_coins + cost5) / (sth_coins + coins5),
    })
df = df["2011-08-01":].dropna()

# 3. The facts from the video
last = df.iloc[-1]
print(f"Latest ({df.index[-1]:%Y-%m-%d}): price {last.price:,.0f}, long-term {last.lth:,.0f} ({last.price / last.lth - 1:+.0%}), "
      f"short-term {last.sth:,.0f} ({last.price / last.sth - 1:+.0%})")
for start, end in (("2011-08", "2012-06"), ("2014-10", "2015-12"), ("2018-11", "2019-06"), ("2022-06", "2023-04")):
    w = df.loc[start:end]
    low, cross = w.price.idxmin(), w.index[w.sth < w.lth][0]
    print(f"Lowest close {low:%Y-%m-%d}, lines crossed {cross:%Y-%m-%d} ({(cross - low).days:+d} days), "
          f"price a year after the cross {df.price[cross + pd.Timedelta(days=365)] / df.price[cross] - 1:+.0%}")
for year in ("2022", "2024", str(df.index[-1].year)):
    print(f"{year}: price above the short-term line on {(df.price > df.sth)[year].mean():.0%} of days")
print("Crossed since March 2023:", "yes" if (df.sth < df.lth)["2023-03-01":].any() else "no")

# --- The chart: the price between the two lines ---------------------------------------------------
style.apply()
fig, ax = plt.subplots(figsize=(12, 7), dpi=160)
c = df["2017-01-01":]
ax.plot(c.index, c.price, color=style.TEXT, lw=1.1, label="Bitcoin price")
ax.plot(c.index, c.lth, color=style.FEATURED, lw=2.2, label="Long-term holder realized price")
ax.plot(c.index, c.sth, color="#4DA3FF", lw=2.2, label="Short-term holder realized price")
ax.set_yscale("log")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.set_title("Bitcoin: what long-term and short-term holders paid", loc="left", pad=24)
ax.text(0, 1.01, f"Daily, to {c.index[-1]:%b %d, %Y}. {CREDIT}", transform=ax.transAxes, color=style.TEXT_QUIET, fontsize=9, va="bottom")
ax.legend(loc="upper left", frameon=False)
fig.tight_layout()
out = HERE / "chart.png"
fig.savefig(out)
print(f"Saved {out}")
