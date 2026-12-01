# Episode 3: the golden cross and the death cross

![Bitcoin's golden crosses and death crosses](chart.png)

## The idea

Add a faster line to the 200-day moving average from [episode 1](../01-200-day-moving-average):
the 50-day moving average, about seven weeks of prices. The 50-day shows the recent trend,
the 200-day the long-term trend.

- **Golden cross:** the 50-day crosses above the 200-day.
- **Death cross:** the 50-day crosses below the 200-day.

## The math

For any day *t*, with *MA50* and *MA200* the 50-day and 200-day moving averages of the price:

```
Gap(t) = MA50(t) - MA200(t)
```

A cross is the day the gap changes sign: negative to positive is golden, positive to negative is death.

In pandas, two more lines on top of episode 1:

```python
ma50 = price.rolling(50).mean()
cross = (ma50 > ma200).astype(int).diff()   # +1 golden, -1 death
```

## What history shows (2012 to Dec 2026)

- 25 crosses: 13 golden, 12 death.
- **They arrive late.** After the 2021 peak, the death cross came 67 days later, with the price
  already down 36%. After the 2022 low, the golden cross came 78 days later, with the price already up 48%.
- **False alarms.** 2020 had three crosses in three months. The March death cross came two weeks
  after the year's low; a year later the price was about 8 times higher.
- **A modest record.** The price was higher a year later after 9 of 12 golden crosses, but it was
  higher a year later on 71% of all days. It was lower a year later after 7 of 12 death crosses.
- **Following it costs you.** Holding only while the 50-day was on top (since 2016, no fees) cut
  the worst fall from 83% to 71%, but ended at about 92x instead of 139x.

## Run it

From the repo root:

```bash
python episodes/03-golden-cross-death-cross/crosses.py
```

Or paste `crosses.pine` into TradingView's Pine Editor on a BTCUSD daily chart.

*Education, not financial advice.*
