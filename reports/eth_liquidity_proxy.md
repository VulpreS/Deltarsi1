# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-16T12:00:00+00:00; **9985** closed candles.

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

### All first fades — 1388 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1388 | 50.9% | +0.045% | +1.086% | -1.079% |
| 12h | 1387 | 50.9% | +0.029% | +1.554% | -1.582% |
| 24h | 1386 | 51.7% | +0.040% | +2.268% | -2.302% |
| 48h | 1382 | 51.7% | +0.045% | +3.302% | -3.357% |
| 72h | 1377 | 53.7% | +0.096% | +4.066% | -4.156% |
| 120h | 1368 | 51.9% | -0.075% | +5.337% | -5.402% |
| 168h | 1360 | 51.2% | -0.067% | +6.323% | -6.325% |

### First fades near liquidity — 1126 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1126 | 50.2% | +0.010% | +1.008% | -1.033% |
| 12h | 1125 | 51.0% | -0.003% | +1.463% | -1.534% |
| 24h | 1124 | 52.8% | +0.060% | +2.151% | -2.187% |
| 48h | 1121 | 51.8% | +0.074% | +3.178% | -3.206% |
| 72h | 1116 | 53.0% | -0.004% | +3.906% | -4.061% |
| 120h | 1107 | 51.2% | -0.212% | +5.180% | -5.389% |
| 168h | 1102 | 51.7% | -0.041% | +6.207% | -6.264% |

### First fades with liquidity sweep — 301 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 301 | 51.5% | +0.085% | +1.186% | -1.103% |
| 12h | 301 | 52.8% | +0.001% | +1.623% | -1.621% |
| 24h | 301 | 53.2% | +0.124% | +2.479% | -2.367% |
| 48h | 300 | 51.3% | +0.040% | +3.471% | -3.484% |
| 72h | 298 | 52.3% | -0.283% | +4.048% | -4.406% |
| 120h | 297 | 50.8% | -0.572% | +5.253% | -5.682% |
| 168h | 293 | 49.8% | -0.279% | +6.273% | -6.539% |

### Near or swept — 1143 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1143 | 50.4% | +0.017% | +1.018% | -1.032% |
| 12h | 1142 | 50.8% | -0.014% | +1.468% | -1.540% |
| 24h | 1141 | 52.8% | +0.045% | +2.152% | -2.201% |
| 48h | 1138 | 51.5% | +0.043% | +3.170% | -3.231% |
| 72h | 1133 | 52.7% | -0.030% | +3.897% | -4.098% |
| 120h | 1124 | 51.2% | -0.208% | +5.184% | -5.419% |
| 168h | 1119 | 51.6% | -0.021% | +6.232% | -6.287% |

### Away from liquidity — 245 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 245 | 53.1% | +0.177% | +1.406% | -1.300% |
| 12h | 245 | 51.4% | +0.230% | +1.956% | -1.777% |
| 24h | 245 | 46.9% | +0.013% | +2.807% | -2.770% |
| 48h | 244 | 52.9% | +0.054% | +3.919% | -3.944% |
| 72h | 244 | 58.2% | +0.682% | +4.849% | -4.426% |
| 120h | 244 | 55.3% | +0.539% | +6.040% | -5.326% |
| 168h | 241 | 49.8% | -0.280% | +6.745% | -6.503% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | +6.40% |
| high | 1668.57 | 8.8 | 5 | +21.21% |
| high | 1844.37 | 8.0 | 5 | +33.98% |
| low | 1633.79 | 7.8 | 3 | +18.68% |
| high | 1496.10 | 6.9 | 3 | +8.68% |
| high | 1656.67 | 6.6 | 4 | +20.34% |
| low | 1751.09 | 6.6 | 2 | +27.20% |
| high | 1466.87 | 6.5 | 7 | +6.56% |
| low | 1652.14 | 6.5 | 6 | +20.01% |
| low | 1619.80 | 6.3 | 3 | +17.67% |
| low | 1734.07 | 5.9 | 2 | +25.97% |
| high | 1731.14 | 5.3 | 3 | +25.75% |
| low | 1367.89 | 5.3 | 2 | -0.63% |
| high | 1487.78 | 5.1 | 4 | +8.08% |
| low | 1537.06 | 5.1 | 2 | +11.66% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
