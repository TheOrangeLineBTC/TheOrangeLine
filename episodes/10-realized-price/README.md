# Episode 10: Realized Price

![Bitcoin price vs. realized price](chart.png)

The first episode of the on-chain series: indicators built from the blockchain itself, not just the price.

## The idea

Every coin move is recorded on the blockchain with its date. So for every coin you can look up the day
it last moved and what Bitcoin was worth that day. The **realized price** takes each coin at the price
on the day it last moved and averages them. It's a rough estimate of what holders paid, on average,
which is why it's often called the market's cost basis.

- Price **above** the realized price: the average holder is in profit, on paper.
- Price **below** it: the average holder is at a loss.

## The math

```
realized cap   = sum over every coin of (coin amount x price on the day it last moved)
realized price = realized cap / coins in circulation
```

On Dec 7, 2026: realized cap about $1.04 trillion, 20.12 million coins, realized price about $51,700.
The usual market cap (every coin at today's price) was about $940 billion, below the realized cap,
which is the same as the price being below the realized price.

Quirks: lost coins, including many mined in the early years, still count at the tiny prices of their
last move, which pulls the average down. And not every move is a sale: an exchange moving coins
between its own wallets counts as a move too.

## The code

```python
import requests
rp = requests.get("https://bitview.space/api/series/realized_price/day1").json()["data"]
# one value per day, the first is 2009-01-01, the last is today (still moving)
```

`realized_price.py` downloads the price and the realized price, prints the facts below, and draws
`chart.png`. No TradingView version this time: the realized price needs blockchain data that Pine
Script can't compute.

Data: [Bitview](https://bitview.space), free, no key, computed from a Bitcoin node with open-source code.
Data terms: CC BY 4.0. Credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it.

## What history shows (2011 to Dec 2026, daily closes)

- **Above most of the time:** the price has been above the realized price on 87% of days.
- **Below only in deep bear markets:** 2011-12, Oct 2014 to Oct 2015, Nov 2018 to Apr 2019, a week in
  March 2020, June 2022 to January 2023, and since early December 2026.
- **Falling below was never the bottom:** after the first day below, the price fell another 65%, 46%,
  29%, 10% and 30%.
- **Two years later it was higher every time** (5 of 5). One year later, 4 of 5 (2014 was the exception, -27%).
- **Each top stretched less:** the price peaked at 4.9x the realized price in 2013, 4.5x in 2017,
  2.8x in 2021 and 2.3x in October 2025.

Education only, not financial advice.
