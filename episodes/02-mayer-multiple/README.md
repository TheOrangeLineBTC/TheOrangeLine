# Episode 2: the Mayer Multiple

![Bitcoin and the Mayer Multiple](chart.png)

## The idea

The 200-day moving average from [episode 1](../01-200-day-moving-average) shows the
big trend. The price rarely sits on that line: sometimes it runs far above it,
sometimes it falls well below it. The Mayer Multiple turns that distance into one
number. It is named after Bitcoin investor and podcaster Trace Mayer, who made it popular.

## The math

For any day *t*, with *P* the daily price and *MA200* its 200-day moving average:

```
Mayer Multiple(t) = P(t) / MA200(t)
```

Example: price $120, average $100, so the multiple is 1.2 (20% above the average).

In pandas it is one more line on top of episode 1:

```python
ma200 = price.rolling(200).mean()
mayer = price / ma200
```

## How to read it

- **1:** the price is sitting on its 200-day average.
- **Above 1:** the price is above its average. 2 means double.
- **Below 1:** the price is below its average. 0.5 means half.
- **2.4:** the level Trace Mayer pointed to. Days above it came near bubble peaks
  (under 4% of days since 2012).
- **Around 0.4 to 0.6:** where the deep lows of 2015, 2018, 2020 and 2022 bottomed out.

## Where it fails

- **The peaks keep shrinking.** Cycle highs: 8.2 (2013), 3.7 (2017), 2.8 (2021),
  1.85 (2024). It has not been above 2.4 since March 2021, so a fixed level may never be
  reached again. Compare with recent cycles instead.
- **Cheap can get cheaper.** It dropped below 0.8 in January 2022 with Bitcoin near
  $36,000. The price kept falling, to under $16,000.
- **The average moves too.** A falling average can push the multiple up while the price
  goes down.
- **It describes the past.** It tells you how stretched the price is, not what happens next.

## Run it

From the repo root:

```bash
python episodes/02-mayer-multiple/mayer.py
```

Or paste `mayer.pine` into TradingView's Pine Editor on a BTCUSD daily chart.

*Education, not financial advice.*
