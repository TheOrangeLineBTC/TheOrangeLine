# Episode 20: MACD (Moving Average Convergence Divergence)

![Bitcoin's price and its MACD over the last year](chart.png)

## The idea

The MACD measures the distance between a fast and a slow average of the price. When the price speeds up, the distance
grows. When the move loses strength, it shrinks. Gerald Appel created it in the late 1970s.

- **MACD line** = 12-day exponential average - 26-day exponential average
- **Signal line** = 9-day exponential average of the MACD line
- **Histogram** = MACD line - signal line

A **bullish cross** is the MACD closing above its signal line, a **bearish cross** is the opposite. Above zero, the fast
average is on top; below zero, the slow one is.

## What the data shows (January 1, 2027)

- **Most bullish signals lost money**: of 163 completed since 2014, 69 ended higher (42%). The average gain was 19%, the
  average loss 5%, so a few long trends made up for many small losses.
- **As a forecast, one cross says little**: Bitcoin was higher 30 days later 57% of the time, against 55% from any day.
- **Following every signal since 2020** gave about 6.9x, against 6.8x for holding, with a worst fall of 52% instead of 77%.
  That took 182 trades at 0.1% each, before taxes. The result depends a lot on the start date, so try others.
- **The MACD is in dollars**: to compare different years, divide it by the slow average.

## The code

`macd.py` downloads the prices from Bitview, prints the facts from the video and draws `chart.png`. The numbers move with
each new day. `macd.pine` is the TradingView version, with a percentage option.

```
python episodes/20-macd/macd.py
python episodes/20-macd/macd.py --csv price.csv   # offline: columns date,price
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
