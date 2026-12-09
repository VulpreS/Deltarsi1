# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-09T13:00:00+00:00; **9818** closed candles.

## What the proxy means

This is **NOT CoinGlass liquidation heatmap**. It uses confirmed local swing highs/lows as potential stop-liquidity clusters, weights them by relative candle volume, merges levels within 0.35%, and expires zones after 30 days without a new confirmed pivot. There is no open-interest, leverage, or actual liquidation-position data.
Swing pivots are confirmed only **3 hours later**; all signals use zones known before the signal candle. A level's strength is a heuristic, not an estimated dollar amount of liquidations.

## Signal definitions

- DeltaRSI: SMA21 → RSI12 Wilder → EMA7 → mirrored signed log delta.
- Entry event: first reduction in absolute histogram magnitude after an increase, with same delta sign on both latest bars. This corresponds to fading, not a separately audited exact RGB/color transition.
- Positive delta implies hypothetical short, negative delta hypothetical long.
- Near: relevant prior high (for short) / low (for long) is within 0.5% of signal candle close.
- Sweep: signal candle wicks beyond a pre-existing relevant level, but closes back inside; preceding close must have been on the inside.
- Entry price: signal candle close. MFE/MAE from subsequent candle high/low; intrabar ordering not modeled.

## Groups

### All first fades — 1361 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1360 | 50.8% | +0.049% | +1.089% | -1.073% |
| 12h | 1359 | 51.0% | +0.041% | +1.559% | -1.569% |
| 24h | 1358 | 51.7% | +0.042% | +2.272% | -2.291% |
| 48h | 1354 | 51.2% | +0.014% | +3.280% | -3.373% |
| 72h | 1350 | 53.1% | +0.071% | +4.041% | -4.180% |
| 120h | 1347 | 51.8% | -0.092% | +5.331% | -5.410% |
| 168h | 1340 | 51.4% | -0.061% | +6.294% | -6.287% |

### First fades near liquidity — 1102 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1102 | 50.2% | +0.015% | +1.010% | -1.028% |
| 12h | 1101 | 51.3% | +0.013% | +1.469% | -1.519% |
| 24h | 1100 | 53.0% | +0.068% | +2.157% | -2.170% |
| 48h | 1098 | 51.4% | +0.049% | +3.159% | -3.218% |
| 72h | 1098 | 52.4% | -0.037% | +3.883% | -4.083% |
| 120h | 1097 | 51.4% | -0.198% | +5.191% | -5.384% |
| 168h | 1093 | 52.0% | -0.014% | +6.208% | -6.214% |

### First fades with liquidity sweep — 293 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 293 | 51.2% | +0.094% | +1.195% | -1.096% |
| 12h | 292 | 53.1% | +0.004% | +1.620% | -1.609% |
| 24h | 292 | 53.4% | +0.122% | +2.487% | -2.360% |
| 48h | 291 | 50.9% | +0.006% | +3.456% | -3.510% |
| 72h | 291 | 51.2% | -0.326% | +4.046% | -4.432% |
| 120h | 291 | 51.5% | -0.526% | +5.289% | -5.670% |
| 168h | 289 | 50.2% | -0.225% | +6.309% | -6.411% |

### Near or swept — 1119 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1119 | 50.4% | +0.022% | +1.020% | -1.026% |
| 12h | 1118 | 51.1% | +0.002% | +1.473% | -1.525% |
| 24h | 1117 | 52.9% | +0.053% | +2.158% | -2.185% |
| 48h | 1115 | 51.0% | +0.017% | +3.151% | -3.243% |
| 72h | 1115 | 52.1% | -0.064% | +3.874% | -4.120% |
| 120h | 1114 | 51.3% | -0.194% | +5.195% | -5.415% |
| 168h | 1110 | 51.8% | +0.005% | +6.233% | -6.238% |

### Away from liquidity — 242 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 241 | 52.7% | +0.175% | +1.408% | -1.287% |
| 12h | 241 | 50.6% | +0.222% | +1.956% | -1.773% |
| 24h | 241 | 46.1% | -0.012% | +2.805% | -2.781% |
| 48h | 239 | 51.9% | -0.002% | +3.882% | -3.980% |
| 72h | 235 | 57.9% | +0.708% | +4.831% | -4.464% |
| 120h | 233 | 54.1% | +0.395% | +5.984% | -5.387% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| high | 1668.57 | 8.8 | 5 | +13.14% |
| high | 1844.37 | 8.0 | 5 | +25.06% |
| low | 1633.79 | 7.8 | 3 | +10.78% |
| high | 1656.67 | 6.6 | 4 | +12.33% |
| low | 1751.09 | 6.6 | 2 | +18.73% |
| low | 1652.14 | 6.5 | 6 | +12.02% |
| low | 1619.80 | 6.3 | 3 | +9.83% |
| low | 1734.07 | 5.9 | 2 | +17.58% |
| high | 2107.40 | 5.9 | 2 | +42.89% |
| high | 1731.14 | 5.3 | 3 | +17.38% |
| low | 1537.06 | 5.1 | 2 | +4.22% |
| high | 1834.78 | 5.0 | 4 | +24.41% |
| low | 1811.18 | 4.9 | 2 | +22.81% |
| high | 1698.64 | 4.8 | 2 | +15.18% |
| high | 1709.59 | 4.6 | 5 | +15.92% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
