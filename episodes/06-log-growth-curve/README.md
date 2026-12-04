# Episode 6: the logarithmic growth curve and its rainbow bands

![The log growth curve and its rainbow bands](chart.png)

## The idea

On a **log scale**, every step up the price axis multiplies the price by the same amount, so the
same distance always means the same percentage move. That's the only way sixteen years of Bitcoin
fit on one readable chart.

Put **time** on a log scale too (days since Bitcoin's first block, Jan 3 2009), and the price
clusters around a fairly straight line. Fit that line, draw it back on a normal time axis, and you
get the **log growth curve**: steep early on, flatter every year. The **rainbow bands** are copies
of the curve at fixed multiples (½x, 2x, 4x, 8x, 16x), each twice the one below.

## The math

A straight-line fit of `log10(price)` against `log10(days since 2009-01-03)`:

```
log10(curve) = a + b * log10(days)      so      curve = 10^a * days^b
```

In NumPy:

```python
days = (price.index - pd.Timestamp("2009-01-03")).days
b, a = np.polyfit(np.log10(days), np.log10(price), 1)
curve = 10 ** a * days ** b
```

With data to Dec 3, 2026: `a = -16.16`, `b = 5.59`. Each time Bitcoin's age doubles, the curve
rises about 48x (2^5.59). It grew about 248% during 2013, and grows about 35% a year today.

## What history shows (Aug 2010 to Dec 3, 2026)

- **Shrinking peaks:** cycle tops at 16.4x the curve (Jun 2011), 10.8x (Dec 2013), 6.4x (Dec 2017),
  3.0x (Nov 2021) and 1.3x (Oct 2025). The same shrinking peaks as the
  [Mayer Multiple](../02-mayer-multiple), seen from a longer view.
- **Steady lows:** cycle lows between about 0.4x and 0.6x the curve (2011, 2015, 2018, 2020, 2022).
- **Dec 3, 2026:** after that day's crash (down as much as 14% intraday), the price
  was about $53,000 against a curve of about $144,000: 0.37x, the furthest below it in more than ten years.

## Where it fails

The curve is fitted in hindsight and moves with new data. Fit it only on prices up to 2013 and
it says about $609k for Dec 2026; up to 2017, $148k; up to 2021, $203k; all data, $144k. Since 2022 the
price spent only 35% of days above the curve, which may mean growth is slowing faster than this
shape assumes. There's no mechanism forcing Bitcoin to follow any curve: use it to judge how
stretched or depressed the price is, not as a price target.

## Run it

From the repo root:

```bash
python episodes/06-log-growth-curve/log_growth_curve.py
```

Or paste `log_growth_curve.pine` into TradingView's Pine Editor on a BTCUSD chart.

*Education, not financial advice.*
