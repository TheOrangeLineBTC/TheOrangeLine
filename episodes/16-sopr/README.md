# Episode 16: SOPR (Spent Output Profit Ratio)

![Bitcoin price, 7-day SOPR and the holder SOPRs](chart.png)

Part 7 of the on-chain series.

## The math

```
SOPR = what the coins moved today sold for / what the same coins were worth when they last moved
```

One coin that last moved at $60,000 and is sold at $45,000 has a ratio of 0.75. SOPR does this for every
coin that moved in a day, weighted by dollar value. On Dec 17, 2026 the daily SOPR was about 0.87: those coins
sold for about 87 cents per dollar they were worth when they last moved. The daily number is noisy, so the
video uses the 7-day version (one week of spending in one ratio).

## How to read it

- **Above 1**: coins are being sold at a profit, on average. **Below 1**: at a loss. **1** = break even.
- **Bull markets**: 1 tends to act as a floor (holders don't sell at a loss, so dips below 1 are short).
- **Bear markets**: 1 tends to act as a ceiling (holders sell as soon as they're back to break even).
- **Below 0.96**: capitulation. Rare before 2026 (20 days since 2012), near the 2018, 2020 and 2022 bottoms.
- **Short-term vs. long-term holders**: the same ratio for coins that moved in the last 155 days, and for older coins.

## The code

`sopr.py` downloads the price and the SOPR series from Bitview, prints the facts from the video (the current
streaks below 1 and 0.96, the deepest dips, what came a year later, the holder SOPRs) and draws `chart.png`.

```
python episodes/16-sopr/sopr.py
python episodes/16-sopr/sopr.py --csv sopr.csv   # offline: columns date,price,sopr_1w
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
