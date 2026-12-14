# Episode 14: Hash Ribbons

![Bitcoin price with Hash Ribbons buy signals, and the hash rate ribbons](chart.png)

Part 5 of the on-chain series. It watches the miners through the network's computing power (hash rate).

## The math

```
ribbons      = 30-day and 60-day averages of the hash rate
capitulation = 30-day average below the 60-day average
recovery     = 30-day average crosses back above the 60-day average
buy signal   = first day of a recovery with the price's 10-day average above its 20-day average
```

Created by Charles Edwards (Capriole Investments) in 2019. Like the video, the code ignores capitulations
shorter than 7 days. On Dec 14, 2026: 30-day average about 1,012 EH/s, 60-day about 1,014 EH/s, so the
30-day was 0.3% below: a capitulation that started on Nov 24.

## How to read it

- **Capitulation**: miners are switching machines off faster than new ones arrive, usually because the
  machines cost more to run than they earn (a falling price, a halving, or in 2021 China's mining ban, when
  the 30-day average fell 42%).
- **The signal, 2011 to 2024**: 16 signals, 15 higher a year later, median +204%. January 2019 ($3,637) and
  January 2023 ($20,878) came a few weeks after bear-market bottoms. The miss: August 2021 (-46% a year later).
- **Since 2025**: 6 signals, 5 of them lower 90 days later, and all 6 above the Dec 14, 2026 price.
  In 2026 the ribbons spent 206 of 348 days in capitulation.

## The code

`hash_ribbons.py` downloads the hash rate and the price from Bitview, prints the facts from the video
(capitulations, days in capitulation this year, every buy signal with the price 90 days and a year later)
and draws `chart.png`.

```
python episodes/14-hash-ribbons/hash_ribbons.py
python episodes/14-hash-ribbons/hash_ribbons.py --csv bitview.csv   # offline: columns date,price,hash_rate (H/s)
```

Data: Bitview (bitview.space), CC BY 4.0. Credit it wherever you show the data.
Education only, not financial advice.
