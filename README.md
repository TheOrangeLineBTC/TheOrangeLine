# Bitcoin indicators, explained simply

The code behind every chart in the **The Orange Line** YouTube series.
Each episode explains one Bitcoin indicator in plain English: what it is,
how to build it, and when it helps (and when it doesn't).

All data is free and needs no API key or account.

## Run it

You need Python 3.10 or newer.

```bash
pip install -r requirements.txt
python episodes/01-200-day-moving-average/ma200.py
```

The script downloads daily Bitcoin prices, builds the indicator, prints a few
facts and saves `chart.png` next to itself. Each episode folder also has a
TradingView version (`.pine`) you can paste into the Pine Editor (except Episodes 9 to 19: the
Fear & Greed Index isn't a TradingView data series, and the realized price, MVRV, MVRV Z-Score, Puell Multiple, Hash Ribbons, NUPL, SOPR and holder realized price need blockchain data,
Episode 17 compares four halving cycles on one calendar, and Episode 18 needs Bitcoin's supply).

## Episodes

| # | Indicator | Code | Video |
|---|-----------|------|-------|
| 1 | 200-day moving average | [episodes/01-200-day-moving-average](episodes/01-200-day-moving-average) | [watch](https://youtu.be/GWnjhPrk32k) |
| 2 | Mayer Multiple | [episodes/02-mayer-multiple](episodes/02-mayer-multiple) | [watch](https://youtu.be/fel0ssZO398) |
| 3 | Golden cross & death cross | [episodes/03-golden-cross-death-cross](episodes/03-golden-cross-death-cross) | [watch](https://youtu.be/4mGxAvBRz54) |
| 4 | Pi Cycle Top | [episodes/04-pi-cycle-top](episodes/04-pi-cycle-top) | [watch](https://youtu.be/LzRBWiauuIY) |
| 5 | 200-week moving average | [episodes/05-200-week-moving-average](episodes/05-200-week-moving-average) | [watch](https://youtu.be/iQqICihbjvw) |
| 6 | Log growth curve & rainbow bands | [episodes/06-log-growth-curve](episodes/06-log-growth-curve) | [watch](https://youtu.be/EcgZAVIaHGs) |
| 7 | Bollinger Bands | [episodes/07-bollinger-bands](episodes/07-bollinger-bands) | [watch](https://youtu.be/SvcGWkkfVnQ) |
| 8 | Relative Strength Index (RSI) | [episodes/08-relative-strength-index](episodes/08-relative-strength-index) | [watch](https://youtu.be/NkKm18OhLXQ) |
| 9 | Crypto Fear & Greed Index | [episodes/09-fear-and-greed-index](episodes/09-fear-and-greed-index) | [watch](https://youtu.be/gpua9Mm4InA) |
| 10 | Realized Price | [episodes/10-realized-price](episodes/10-realized-price) | [watch](https://youtu.be/tKa53IvZs1Y) |
| 11 | MVRV ratio | [episodes/11-mvrv-ratio](episodes/11-mvrv-ratio) | [watch](https://youtu.be/X-4f5xDGovo) |
| 12 | MVRV Z-Score | [episodes/12-mvrv-z-score](episodes/12-mvrv-z-score) | [watch](https://youtu.be/wTh39ADYG98) |
| 13 | Puell Multiple | [episodes/13-puell-multiple](episodes/13-puell-multiple) | [watch](https://youtu.be/OxRPR1sNYbc) |
| 14 | Hash Ribbons | [episodes/14-hash-ribbons](episodes/14-hash-ribbons) | [watch](https://youtu.be/at2RZ4-WzUI) |
| 15 | NUPL (Net Unrealized Profit and Loss) | [episodes/15-nupl](episodes/15-nupl) | [watch](https://youtu.be/ztRNYJkUKRo) |
| 16 | SOPR (Spent Output Profit Ratio) | [episodes/16-sopr](episodes/16-sopr) | [watch](https://youtu.be/ifYTfhptUqg) |
| 17 | Halving cycle | [episodes/17-halving-cycle](episodes/17-halving-cycle) | [watch](https://youtu.be/cS6ECgBFDCk) |
| 18 | Stock-to-Flow | [episodes/18-stock-to-flow](episodes/18-stock-to-flow) | [watch](https://youtu.be/gfXmskXHyyk) |
| 19 | Long-term vs short-term holder realized price | [episodes/19-holder-realized-price](episodes/19-holder-realized-price) | [watch](https://youtu.be/u-av_JSpnGY) |
| 20 | MACD (Moving Average Convergence Divergence) | [episodes/20-macd](episodes/20-macd) | [watch](https://youtu.be/q9wdYfgSsAI) |

Watch them all in order: [Bitcoin Indicators, Explained Simply](https://www.youtube.com/playlist?list=PLNW7rurFaOuw)
The on-chain series (Episode 10 on): [Bitcoin On-Chain Indicators, Explained Simply](https://www.youtube.com/playlist?list=PLQ7wCX6rB-ZU)

## Data

Daily prices come from [Blockchain.com's charts API](https://www.blockchain.com/explorer/charts)
(average USD price across major exchanges, back to 2010). See [`common/data.py`](common/data.py).
Downloads are cached in `data/` for a day.
Episode 9 also reads the [Crypto Fear & Greed Index](https://alternative.me/crypto/fear-and-greed-index/)
from Alternative.me's free API (credit "Source: alternative.me" wherever you show it).
Episodes 10 to 16 read on-chain data (realized price, market cap, realized cap, the value of newly mined coins, the hash rate, long/short-term holder NUPL and SOPR) and daily closes from [Bitview](https://bitview.space),
free and under CC BY 4.0. Episodes 17 and 18 read their daily prices from there too, and Episode 18 the supply. Episode 19 reads the holder data from there and moves its split from 150 to 155 days. Episode 20 reads its daily prices from there (credit "Data: Bitview (bitview.space), CC BY 4.0" wherever you show it).

## Not financial advice

This repo is for education. Indicators describe the past; none of them can
tell you what the price will do next.

## License

MIT, so use the code however you like.
