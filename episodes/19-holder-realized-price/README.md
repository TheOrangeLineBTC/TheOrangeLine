# Episode 19: Long-Term vs Short-Term Holder Realized Price

![What long-term and short-term holders paid, against Bitcoin's price](chart.png)

## The idea

The realized price values every coin at the price on the day it last moved, a rough average of what holders paid. Here it's
split into two groups:

- **Long-term holders**: coins that haven't moved for 155 days or more.
- **Short-term holders**: coins that moved in the last 155 days.

## What the data shows

- **Usual order**: the short-term line is on top, because recent buyers paid more than people who bought long ago.
- **Bear markets**: in 2011, 2015, 2019 and 2022, the short-term line fell below the long-term line within about seven weeks
  of the lowest close (24, 30 and 47 days after it, and 7 days before it).
- **Be careful**: four cases don't make a rule. Bitcoin was higher a year after all four, but since 2012 that's true of about
  70% of all days.

## How the 155-day split is calculated

Bitview publishes the two groups split at 150 days. The code moves the coins aged 150 to 155 days into the short-term group,
using Bitview's daily count of coins turning 150 days old and the price on the day they last moved. It's a close estimate,
not a direct reading: it ignores the few of those coins that moved again within the five days. Other sites can differ a little.

## The code

`holder_realized_price.py` downloads the data from Bitview, prints the facts from the video and draws `chart.png`.

```
python episodes/19-holder-realized-price/holder_realized_price.py
python episodes/19-holder-realized-price/holder_realized_price.py --csv holders.csv   # offline: columns date,price,lth,sth
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
