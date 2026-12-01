# Episode 1: the 200-day moving average

![Bitcoin and its 200-day moving average](chart.png)

## The idea

Bitcoin's price jumps around every day. The 200-day moving average smooths
that out: it's the average price over the last 200 days, recalculated every
day. Plot it on the chart and you get a slow line that shows the big trend.

## The math

For any day *t*, with *P* the daily price:

```
MA200(t) = ( P(t) + P(t-1) + ... + P(t-199) ) / 200
```

1. Take the price for each of the last 200 days.
2. Add them up.
3. Divide by 200.

Tomorrow, drop the oldest day, add the newest, and repeat. In pandas that is one line:

```python
ma200 = price.rolling(200).mean()
```

Bitcoin trades every day, so 200 days is about 6.5 months. In the stock
market, 200 *trading* days is closer to 9.5 months.

## How to read it

- **Price above the line:** the big trend is up.
- **Price below the line:** the big trend is down.
- **Slope of the line:** pointing up means a healthy long-term trend; flattening or
  pointing down means it is losing strength.

## Where it fails

- **It's slow.** It reacts late by design. In March 2018, when Bitcoin crossed below
  the line, it had already fallen more than 50% from its December 2017 peak.
- **Sideways markets fool it.** The price crossed the line 19 times in 2021 and
  17 times in 2025. Most of those "signals" went nowhere.
- **It describes the past.** It is a summary of the last 200 days, not a forecast.

## Run it

From the repo root:

```bash
python episodes/01-200-day-moving-average/ma200.py
```

Or paste `ma200.pine` into TradingView's Pine Editor on a BTCUSD daily chart.

*Education, not financial advice.*
