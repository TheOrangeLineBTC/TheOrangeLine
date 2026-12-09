# Episode 12: The MVRV Z-Score

![Bitcoin price and the MVRV Z-Score](chart.png)

Part 3 of the on-chain series. Same inputs as the MVRV ratio (Episode 11), measured a different way.

## The math

```
Z-Score = (market cap - realized cap) / standard deviation of the market cap
```

The standard deviation uses all of the market cap's history up to each day, so it only uses what was
known on that day. On Dec 8, 2026: market cap about $935 billion, realized cap about $1,039 billion,
a gap of about -$104 billion, divided by a spread of about $623 billion = about -0.17.

## How to read it

- **0**: the market cap equals the realized cap, the same point as an MVRV ratio of 1.
- **Below 0**: the average holder is at a loss, on paper. Exactly the same days as an MVRV ratio below 1,
  so it's the same bottom signal. Since 2011 that has only happened late in bear markets.
- **Above 7**: the classic "overheated" zone. It marked the tops up to early 2021 (7.4, 9.4, 9.7, 7.2).
- **The catch**: the divisor grows with Bitcoin (about $27 billion at the 2017 top, $623 billion now),
  so the peaks kept shrinking anyway: 3.5 at the Nov 2021 high, 3.4 in Dec 2024, 2.5 at the Oct 2025 top.

## The code

`mvrv_z_score.py` downloads the price, market cap and realized cap from Bitview, prints the facts from the
video (share of days per zone, the low and high of each cycle, the growing divisor, what came a year later)
and draws `chart.png`.

```
python episodes/12-mvrv-z-score/mvrv_z_score.py
python episodes/12-mvrv-z-score/mvrv_z_score.py --csv bitview.csv   # offline: columns date,price,market_cap,realized_cap
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
