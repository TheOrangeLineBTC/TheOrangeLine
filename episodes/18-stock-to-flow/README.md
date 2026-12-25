# Episode 18: Stock-to-Flow

![The stock-to-flow model price against Bitcoin's price](chart.png)

## The idea

Stock-to-flow measures scarcity: how much of something exists, divided by how much is added each year. In March 2019,
PlanB turned Bitcoin's stock-to-flow into a price model:

```
stock-to-flow      = (coins that exist - 1 million) / coins added in the last 365 days
model market value = exp(14.6) * stock-to-flow ^ 3.3
model price        = model market value / coins that exist
```

## What the data shows

- **One impressive call**: the article forecast $55,000 after the 2020 halving, with Bitcoin near $4,000. It closed above
  that level in February 2021, but the average between the 2020 and 2024 halvings was about $32,800.
- **Then a big miss**: after the 2024 halving the model price rose about ten times. The actual price didn't follow.
- **Why**: the formula has no demand in it, it was fitted on data with only two halvings, and it has no upper limit.

## A note on the numbers

The video uses weekly supply values and says the model was at about $64,600 the day before the 2024 halving. This code uses
exact daily supply, which gives about $64,200. The actual price that day was about $63,700.

## The code

`stock_to_flow.py` downloads the data from Bitview, prints the facts from the video and draws `chart.png`.

```
python episodes/18-stock-to-flow/stock_to_flow.py
python episodes/18-stock-to-flow/stock_to_flow.py --csv bitcoin.csv   # offline: columns date,price,supply
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
