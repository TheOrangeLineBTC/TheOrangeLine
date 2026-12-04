# Episode 8: The Relative Strength Index (RSI)

![Relative Strength Index](chart.png)

## The idea

The RSI measures momentum: not where the price is, but how strongly it has been moving up or
down recently. It compares the average gain with the average loss over the last 14 periods and
puts the result on a scale from 0 to 100. Around 50, gains and losses have balanced out; near 100,
almost every recent move was up; near 0, almost every move was down. Above 70 is called
"overbought" and below 30 "oversold". Introduced by J. Welles Wilder Jr. in 1978.

## The math

```
change   = today's price − yesterday's price
avg gain = average of the up moves over the last 14 periods   (down days count as 0)
avg loss = average of the down moves over the last 14 periods (up days count as 0)
RS       = avg gain / avg loss
RSI      = 100 − 100 / (1 + RS)
```

Wilder smooths the two averages so older days fade out gradually instead of dropping off all at
once (an exponential average with alpha = 1/14). That's what charting apps show. In pandas:

```python
change = price.diff()
gain = change.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
loss = (-change).clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
rsi = 100 - 100 / (1 + gain / loss)
```

14, 70 and 30 are Wilder's defaults. The 14 periods don't have to be days: on TradingView they
follow the chart's timeframe, so the same RSI works on weekly, hourly or one-minute charts.
This episode uses daily prices.

## What history shows (2014 to Dec 2026, daily)

- **Above 70 on 11% of days, below 30 on 4%.** Strong rallies have been far more common than deep selloffs.
- **Overbought has usually meant strength:** each time the RSI crossed above 70, the price was
  higher 30 days later 76% of the time (45 cases). Each time it crossed below 30, only 49% (37 cases).
- **Riding the zone:** from Oct 21 to Nov 14, 2023 the RSI stayed above 70 for 25 days while the
  price climbed from about $29,700 to $36,500; three months later it was above $48,000.
- **Divergence:** in October 2021 the price reached about $66,000 with an RSI near 79; the November
  2021 cycle top at about $67,600 came with an RSI of only 68.
- **December 2026:** the RSI fell below 30 on Nov 13, 2026 and stayed there for 22 days in a row
  (to Dec 4), the longest stretch in the data. Previous record: 14 days in November 2018.

## Run it

From the repo root:

```bash
python episodes/08-relative-strength-index/rsi.py
```

Or paste `rsi.pine` into TradingView's Pine Editor on a BTCUSD chart.

*Education, not financial advice.*
