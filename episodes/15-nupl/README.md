# Episode 15: NUPL (Net Unrealized Profit and Loss)

![Bitcoin price, NUPL and the holder NUPLs](chart.png)

Part 6 of the on-chain series.

## The math

```
NUPL = (market cap - realized cap) / market cap
     = 1 - realized price / price
```

The market cap values every coin at today's price. The realized cap values each coin at the price on
the day it last moved on the blockchain (see Episode 10). The difference is the market's net paper profit
or loss. On Dec 16, 2026: market cap about $860 billion, realized cap about $1.01 trillion, a paper loss of
about $155 billion, so NUPL about -0.18.

It is the same data as MVRV (Episode 11), seen as a share instead of a ratio: NUPL = 1 - 1 / MVRV.

## How to read it

- **Below 0, Capitulation**: the market as a whole is at a paper loss. Every major bottom since 2012 was here.
- **0 to 0.25, Hope / Fear**; **0.25 to 0.5, Optimism / Anxiety**; **0.5 to 0.75, Belief / Denial**.
- **Above 0.75, Euphoria / Greed**: the 2013 and 2017 tops. The later peaks fell short (0.75, 0.64, 0.56 at the 2025 high).
- **Long-term vs. short-term holders**: the same calculation for coins unmoved for 155+ days, and for everything newer.

## The code

`nupl.py` downloads the price, realized price and the holder NUPLs from Bitview, prints the facts from the
video (share of days per zone, the low and high of each cycle, what came a year later, when long-term holders
went below 0) and draws `chart.png`.

```
python episodes/15-nupl/nupl.py
python episodes/15-nupl/nupl.py --csv bitview.csv   # offline: columns date,realized_price,price
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
