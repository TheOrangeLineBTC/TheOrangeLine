# Episode 17: The Halving cycle

![Bitcoin's four halving cycles on one calendar](chart.png)

## The idea

Every 210,000 blocks (about four years) the new bitcoin paid per block is cut in half. The halving cycle is the
idea that this sets Bitcoin's rhythm. To test it, line up every cycle on its halving day:

```
multiple = price / closing price on the halving day
```

## What the data shows

- **The calendar is steady**: the last three highs came 525, 547 and 534 days after a halving.
- **The gains fade**: 93x, 30x, 7.8x and 1.9x from the halving day to the high.
- **The sample is small**: the price was higher a year after all four halvings, but that is also true of about
  71% of all days, so four in a row would happen by luck about one time in four.

## The code

`halving_cycle.py` downloads the price from Bitview, prints the facts from the video and draws `chart.png`.

```
python episodes/17-halving-cycle/halving_cycle.py
python episodes/17-halving-cycle/halving_cycle.py --csv price.csv   # offline: columns date,price
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
