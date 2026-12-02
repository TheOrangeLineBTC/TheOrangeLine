# Episode 5: the 200-week moving average

![The 200-week moving average](chart.png)

## The idea

The [200-day moving average](../01-200-day-moving-average) from episode 1, stretched out: the
average of the last **200 weekly closing prices**, almost four years. That's close to the length
of one full Bitcoin cycle, so the line averages a boom and a bust together and moves very slowly.
It has sat near most of Bitcoin's major lows, which is why some people call it the "cycle floor".

## The math

Take the closing price at the end of each week (here, the Sunday price), then:

```
200-week average = (sum of the last 200 weekly closes) / 200
```

In pandas:

```python
weekly = price.resample("W-SUN").last()   # one close per week
wma200 = weekly.rolling(200).mean()
```

On a daily chart, the unfinished current week counts with today's price, the way TradingView
draws it: the last 199 finished weeks plus today, divided by 200.

## What history shows (mid-2014 to Dec 2026)

- **The line has never fallen**, not for a single week. Each new week replaces a price from
  almost four years earlier, and so far that older price has always been lower.
- **Lows near the line:** January 2015 ($172, 11% below), December 2018 ($3,232, 1% above),
  March 2020 ($4,830, 12% below).
- **Not a hard floor:** in 2022 the price stayed under the line, on and off, for about nine
  months, and the November 2022 low ($15,760) was 35% below it.
- **Shrinking peaks:** at its widest, the price was 15.5x the line (Dec 2017), 6.1x (Mar 2021)
  and 2.5x (Dec 2024).
- Only about 9% of days closed below the line. Every one of them with a year of data since was
  higher a year later (median +121%), versus 69% of all days. Those days come from only a few
  stretches (2015, 2020, 2022, 2023), so treat that as a small sample.

## Run it

From the repo root:

```bash
python episodes/05-200-week-moving-average/wma200.py
```

Or paste `wma200.pine` into TradingView's Pine Editor on a BTCUSD chart.

*Education, not financial advice.*
