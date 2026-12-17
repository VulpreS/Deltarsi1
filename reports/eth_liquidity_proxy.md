# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-17T07:00:00+00:00; **10004** closed candles.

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

### All first fades — 1389 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1389 | 50.9% | +0.046% | +1.087% | -1.078% |
| 12h | 1389 | 51.0% | +0.038% | +1.561% | -1.580% |
| 24h | 1388 | 51.8% | +0.043% | +2.275% | -2.299% |
| 48h | 1386 | 51.7% | +0.030% | +3.297% | -3.371% |
| 72h | 1381 | 53.7% | +0.112% | +4.080% | -4.155% |
| 120h | 1372 | 51.8% | -0.089% | +5.337% | -5.409% |
| 168h | 1363 | 51.4% | -0.049% | +6.334% | -6.316% |

### First fades near liquidity — 1126 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1126 | 50.2% | +0.010% | +1.008% | -1.033% |
| 12h | 1126 | 51.1% | +0.003% | +1.469% | -1.532% |
| 24h | 1126 | 52.9% | +0.064% | +2.160% | -2.184% |
| 48h | 1124 | 51.7% | +0.055% | +3.171% | -3.222% |
| 72h | 1120 | 53.0% | +0.016% | +3.923% | -4.060% |
| 120h | 1111 | 51.1% | -0.230% | +5.181% | -5.397% |
| 168h | 1102 | 51.7% | -0.041% | +6.207% | -6.264% |

### First fades with liquidity sweep — 301 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 301 | 51.5% | +0.085% | +1.186% | -1.103% |
| 12h | 301 | 52.8% | +0.001% | +1.623% | -1.621% |
| 24h | 301 | 53.2% | +0.124% | +2.479% | -2.367% |
| 48h | 301 | 51.2% | +0.021% | +3.465% | -3.496% |
| 72h | 300 | 52.7% | -0.222% | +4.098% | -4.383% |
| 120h | 297 | 50.8% | -0.572% | +5.253% | -5.682% |
| 168h | 293 | 49.8% | -0.279% | +6.273% | -6.539% |

### Near or swept — 1143 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1143 | 50.4% | +0.017% | +1.018% | -1.032% |
| 12h | 1143 | 50.8% | -0.008% | +1.473% | -1.539% |
| 24h | 1143 | 52.8% | +0.049% | +2.161% | -2.198% |
| 48h | 1141 | 51.4% | +0.024% | +3.164% | -3.246% |
| 72h | 1137 | 52.8% | -0.010% | +3.914% | -4.097% |
| 120h | 1128 | 51.1% | -0.225% | +5.185% | -5.427% |
| 168h | 1119 | 51.6% | -0.021% | +6.232% | -6.287% |

### Away from liquidity — 246 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 246 | 53.3% | +0.185% | +1.411% | -1.295% |
| 12h | 246 | 51.6% | +0.248% | +1.969% | -1.771% |
| 24h | 245 | 46.9% | +0.013% | +2.807% | -2.770% |
| 48h | 245 | 53.1% | +0.059% | +3.916% | -3.951% |
| 72h | 244 | 58.2% | +0.682% | +4.849% | -4.426% |
| 120h | 244 | 55.3% | +0.539% | +6.040% | -5.326% |
| 168h | 244 | 50.4% | -0.174% | +6.801% | -6.449% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | +4.09% |
| high | 1668.57 | 8.8 | 5 | +18.57% |
| high | 1844.37 | 8.0 | 5 | +31.06% |
| low | 1633.79 | 7.8 | 3 | +16.10% |
| low | 1301.96 | 7.0 | 2 | -7.48% |
| high | 1496.10 | 6.9 | 3 | +6.32% |
| high | 1656.67 | 6.6 | 4 | +17.73% |
| low | 1751.09 | 6.6 | 2 | +24.44% |
| high | 1466.87 | 6.5 | 7 | +4.24% |
| low | 1652.14 | 6.5 | 6 | +17.40% |
| low | 1619.80 | 6.3 | 3 | +15.11% |
| low | 1734.07 | 5.9 | 2 | +23.23% |
| high | 1731.14 | 5.3 | 3 | +23.02% |
| low | 1367.89 | 5.3 | 2 | -2.79% |
| high | 1487.78 | 5.1 | 4 | +5.73% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
