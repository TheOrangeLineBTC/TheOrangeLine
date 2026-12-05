# Episode 9: The Crypto Fear & Greed Index

![Crypto Fear & Greed Index](chart.png)

## The idea

The Crypto Fear & Greed Index squeezes the mood of the market into one number from 0 to 100,
once a day. 0 means extreme fear, 100 means extreme greed. It's published by
[Alternative.me](https://alternative.me/crypto/fear-and-greed-index/), and its history goes back to
February 2018. The thinking behind it: extreme fear can mean investors are too worried, which could
be an opportunity; extreme greed can mean the market is due for a pullback.

| Zone | Range |
|---|---|
| Extreme fear | 0 to 25 |
| Fear | 26 to 46 |
| Neutral | 47 to 54 |
| Greed | 55 to 75 |
| Extreme greed | 76 to 100 |

## What goes into it

Alternative.me lists these inputs and weights:

| Input | Weight | What it looks at |
|---|---|---|
| Volatility | 25% | Price swings and drawdowns vs. the last 30 and 90 days |
| Momentum & volume | 25% | Buying volume and momentum vs. the same averages |
| Social media | 15% | How much people post about Bitcoin and how fast posts get reactions |
| Surveys | 15% | Weekly polls, **currently paused** |
| Bitcoin dominance | 10% | Bitcoin's share of the crypto market (rising dominance counts as fear) |
| Search trends | 10% | Google Trends for Bitcoin-related searches |

They don't publish how each input is scored, or how the paused survey's 15% is spread across the
rest, so the index can't be recalculated from outside. This code reads the published values.

CoinMarketCap publishes a separate index with the same name and its own recipe; its history starts in
mid-2023, so its readings don't match this one.

## The code

```python
import requests
data = requests.get("https://api.alternative.me/fng/?limit=0").json()["data"]
index = [int(day["value"]) for day in data]   # newest first
```

`fear_and_greed.py` downloads the full history, compares it with Bitcoin's price, prints the facts
below, and draws `chart.png`. No TradingView version this time: the index isn't available as a
TradingView data series.

Data terms: Alternative.me asks that you credit "Source: alternative.me" next to the data wherever you
show it.

## What history shows (Feb 2018 to Dec 2026, daily)

- **Fear has been more common than greed:** 24% of days in extreme fear and 29% in fear, against 26% in
  greed and 9% in extreme greed.
- **It mostly follows the price:** its correlation with Bitcoin's price relative to its 90-day average
  is 0.83.
- **Extreme greed hasn't marked the tops:** from November 2020 to February 2021 it read 90 or more on
  65 days while the price went from about $15,600 to $54,000. At the October 2025 top it read only 70.
- **Extreme fear hasn't reliably marked the bottoms:** each time it first dropped into extreme fear,
  the price was higher three months later only 6 times out of 14 (any day: 54%). Readings of 10 or
  lower did better, 8 of 11 times, but a year later only 3 of 9.

Education only, not financial advice.
