# Episode 7: Bollinger Bands

![Bollinger Bands](chart.png)

## The idea

A short moving average with a band above and below it. The bands sit two standard deviations
away from the average, so they spread apart when the price swings a lot and pull in close when
it goes quiet. They show two things at once: where the price usually sits, and how much it has
been moving. Created by John Bollinger in the early 1980s.

## The math

```
middle band = average of the last 20 prices
upper band  = middle + 2 × standard deviation of those 20 prices
lower band  = middle − 2 × standard deviation
bandwidth   = (upper − lower) / middle
%B          = (price − lower) / (upper − lower)      0 = lower band, 1 = upper band
```

In pandas:

```python
middle = price.rolling(20).mean()
sd = price.rolling(20).std(ddof=0)
upper, lower = middle + 2 * sd, middle - 2 * sd
```

20 and 2 are John Bollinger's defaults. The 20 periods don't have to be days: on TradingView they
follow the chart's timeframe, so the same bands work on weekly, hourly or one-minute charts.
This episode uses daily prices.

## What history shows (2014 to Dec 2026, daily)

- **Inside the bands 87% of days**, not the textbook 95%: above the upper band 8%, below the lower band 5%.
- **Squeezes:** 18 times since 2014, bandwidth fell into its tightest 5%. In 12 of them the price
  moved at least 10% within a month, but 10 broke up and 8 broke down. In 2026 the August squeeze
  was followed by a 29% rise and the late-October squeeze by a 27% fall.
- **Outside the bands usually means a trend, not a reversal:** after a close above the upper band,
  the price was higher 30 days later 59% of the time; after a close below the lower band, only 43%.
- **Riding a band:** from October 2020 to January 2021 the price spent 71 of 93 days near the top
  of its bands while it climbed from about $10,700 to $39,500.

## Run it

From the repo root:

```bash
python episodes/07-bollinger-bands/bollinger_bands.py
```

Or paste `bollinger_bands.pine` into TradingView's Pine Editor on a BTCUSD chart.

*Education, not financial advice.*
