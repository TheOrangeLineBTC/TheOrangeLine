# Episode 13: The Puell Multiple

![Bitcoin price and the Puell Multiple](chart.png)

Part 4 of the on-chain series. It looks at Bitcoin from the miners' side: what the coins they mine are worth.

## The math

```
Puell Multiple = dollar value of the coins mined today / its 365-day average
```

Every block pays a fixed reward (3.125 bitcoin since April 2024), about 144 blocks a day, so roughly
450 new coins a day. Fees are left out, as in David Puell's original (they were under 1% of miners' income
over the past year). On Dec 10, 2026: about $20.7 million mined in the last 24 hours, against a 365-day
average of about $33.2 million = about 0.62.

The daily value jumps with the number of blocks found each day, so the chart draws a 7-day average.

## How to read it

- **Below 0.5**: miners earning far below normal. Every bear-market low since 2011 went below 0.5
  (0.29, 0.31, 0.31, 0.38, 0.34). It hasn't been there since December 2022.
- **Above 4**: the classic "overheated" zone. It marked the tops of 2013 (10.2) and 2017 (6.8), and it
  hasn't been above 4 since January 2018.
- **Halvings**: the reward per block halves overnight, but the 365-day average remembers the old reward,
  so the multiple drops sharply after every halving (to 0.63, 0.59, 0.38 and 0.52).
- **Shrinking peaks**: 3.4 in 2021, 2.4 in 2024, 1.5 in 2025, and only about 1.06 at the Oct 2025 all-time high.

## The code

`puell_multiple.py` downloads the price and the dollar value of newly mined coins from Bitview, prints the
facts from the video (share of days per zone, the low and high of each cycle, the drop after each halving,
what came a year later) and draws `chart.png`.

```
python episodes/13-puell-multiple/puell_multiple.py
python episodes/13-puell-multiple/puell_multiple.py --csv bitview.csv   # offline: columns date,price,subsidy_usd
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
