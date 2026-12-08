# Episode 11: The MVRV Ratio

![Bitcoin price and the MVRV ratio](chart.png)

Part 2 of the on-chain series. MVRV stands for **Market Value to Realized Value**.

## The math

```
MVRV = market cap / realized cap
     = price / realized price        (both count the same coins)
```

The market cap values every coin at today's price. The realized cap values each coin at the price on
the day it last moved on the blockchain (see Episode 10). On Dec 8, 2026: market cap about $930 billion,
realized cap about $1.04 trillion, so MVRV about 0.90.

## How to read it

- **1**: the price equals the realized price, the market's rough cost basis.
- **2**: the average coin is worth double what it last moved for.
- **Below 1**: the average holder is at a loss, on paper. Since 2011 that has only happened late in bear markets.
- **Above 3.5**: the classic "overheated" zone. It marked the tops up to early 2021, but the peaks keep
  shrinking (8.2, 6.0, 4.7, 4.0, then 2.8 and 2.3), so a fixed line no longer catches them.

## The code

`mvrv_ratio.py` downloads the price and the realized price from Bitview, prints the facts from the
video (share of days per zone, the low and high of each cycle, what came a year later) and draws `chart.png`.

```
python episodes/11-mvrv-ratio/mvrv_ratio.py
python episodes/11-mvrv-ratio/mvrv_ratio.py --csv bitview.csv   # offline: columns date,realized_price,price
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
