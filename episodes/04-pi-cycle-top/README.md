# Episode 4: the Pi Cycle Top indicator

![The Pi Cycle Top indicator](chart.png)

## The idea

Like the golden cross in [episode 3](../03-golden-cross-death-cross), this is two moving averages
crossing, but tuned to look for cycle tops:

- the **111-day moving average** (a bit under four months of prices), and
- the **350-day moving average, multiplied by two**.

The signal is the day the 111-day average crosses above the doubled line. For that to happen, the
last four months have to average twice the price of the last year, which only happens in the
steepest part of a rally. The indicator was published in 2019 by analyst Philip Swift. The name
comes from 350 / 111 = 3.153, close to pi; the two lengths were chosen to fit past tops.

## The math

For any day *t*, with *MA111* and *MA350* the 111-day and 350-day moving averages of the price:

```
Ratio(t) = MA111(t) / (2 x MA350(t))
```

The indicator fires on the day the ratio rises above 1.

In pandas:

```python
ma111 = price.rolling(111).mean()
ma350x2 = 2 * price.rolling(350).mean()
above = ma111 > ma350x2
signal = above & ~above.shift(1, fill_value=True)   # True on the day it crosses
```

## What history shows (2012 to Dec 2026)

- **Four signals**, each within three days of a major high: April 2013, December 2013,
  December 2017 (the exact day of the peak) and April 2021. Within a year of those highs, the
  price fell 71%, 72%, 83% and 53%.
- **Two misses.** At the November 2021 top ($67,562) and the October 2025 top ($124,777), the
  111-day average reached only about 57% of the doubled line. No signal either time.
- **Why it faded.** At the four hits the 111-day average was twice the 350-day; at the last two
  tops it was only 1.14 times. Rallies have become slower and less extreme.
- **Fitted to the past.** Three of the four hits were known when the indicator was published
  in 2019. Since then: one hit, two missed cycle tops.

## Run it

From the repo root:

```bash
python episodes/04-pi-cycle-top/pi_cycle.py
```

Or paste `pi_cycle.pine` into TradingView's Pine Editor on a BTCUSD daily chart.

*Education, not financial advice.*
