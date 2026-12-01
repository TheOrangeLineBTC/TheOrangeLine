"""Free daily Bitcoin data, no API key needed.

Source: Blockchain.com's public charts API (https://www.blockchain.com/explorer/charts).
It returns one price per day (the average USD market price across major exchanges)
going back to 2009. The first year has a price of 0, so we drop those rows.

Downloads are cached in the data/ folder for one day, so re-running a script is instant.
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
API = "https://api.blockchain.info/charts/{chart}?timespan=all&format=json&sampled=false"
CACHE_HOURS = 24


def load_chart(chart: str = "market-price") -> pd.Series:
    """Download one Blockchain.com chart as a daily pandas Series (index = date).

    Useful charts for this series: market-price, hash-rate, miners-revenue,
    total-bitcoins, trade-volume.
    """
    DATA_DIR.mkdir(exist_ok=True)
    cache = DATA_DIR / f"{chart}.csv"

    fresh = cache.exists() and (time.time() - cache.stat().st_mtime) < CACHE_HOURS * 3600
    if not fresh:
        reply = requests.get(API.format(chart=chart), timeout=60)
        reply.raise_for_status()
        rows = reply.json()["values"]  # [{"x": unix_seconds, "y": value}, ...]
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["x"], unit="s").dt.normalize()
        df[["date", "y"]].rename(columns={"y": chart}).to_csv(cache, index=False)

    df = pd.read_csv(cache, parse_dates=["date"]).set_index("date")
    series = df[chart]
    series = series[series > 0]          # drop the early days with no price
    series = series.asfreq("D").interpolate()  # fill the odd missing day
    return series


def load_btc_price() -> pd.Series:
    """Daily Bitcoin price in US dollars."""
    return load_chart("market-price").rename("price")
