# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-12T15:00:00+00:00; **9892** closed candles.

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

### All first fades — 1373 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1372 | 50.9% | +0.049% | +1.088% | -1.076% |
| 12h | 1371 | 51.2% | +0.047% | +1.561% | -1.569% |
| 24h | 1369 | 51.9% | +0.051% | +2.277% | -2.290% |
| 48h | 1364 | 51.3% | +0.023% | +3.296% | -3.368% |
| 72h | 1361 | 53.3% | +0.069% | +4.053% | -4.178% |
| 120h | 1354 | 51.8% | -0.078% | +5.339% | -5.413% |
| 168h | 1349 | 51.4% | -0.055% | +6.330% | -6.329% |

### First fades near liquidity — 1112 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1111 | 50.3% | +0.015% | +1.008% | -1.029% |
| 12h | 1110 | 51.4% | +0.018% | +1.472% | -1.518% |
| 24h | 1108 | 53.1% | +0.076% | +2.161% | -2.170% |
| 48h | 1103 | 51.3% | +0.047% | +3.167% | -3.218% |
| 72h | 1102 | 52.5% | -0.035% | +3.891% | -4.080% |
| 120h | 1098 | 51.4% | -0.201% | +5.187% | -5.388% |
| 168h | 1097 | 51.9% | -0.033% | +6.210% | -6.262% |

### First fades with liquidity sweep — 298 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 297 | 51.2% | +0.086% | +1.189% | -1.105% |
| 12h | 297 | 52.9% | +0.012% | +1.628% | -1.614% |
| 24h | 297 | 53.2% | +0.122% | +2.481% | -2.362% |
| 48h | 294 | 50.3% | -0.009% | +3.460% | -3.510% |
| 72h | 293 | 51.5% | -0.318% | +4.055% | -4.429% |
| 120h | 291 | 51.5% | -0.526% | +5.289% | -5.670% |
| 168h | 291 | 49.8% | -0.289% | +6.271% | -6.542% |

### Near or swept — 1129 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1128 | 50.5% | +0.022% | +1.018% | -1.028% |
| 12h | 1127 | 51.2% | +0.007% | +1.476% | -1.525% |
| 24h | 1125 | 53.0% | +0.061% | +2.162% | -2.185% |
| 48h | 1120 | 51.0% | +0.016% | +3.160% | -3.243% |
| 72h | 1119 | 52.3% | -0.061% | +3.882% | -4.118% |
| 120h | 1115 | 51.3% | -0.197% | +5.191% | -5.418% |
| 168h | 1114 | 51.7% | -0.013% | +6.235% | -6.285% |

### Away from liquidity — 244 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 244 | 52.9% | +0.176% | +1.409% | -1.297% |
| 12h | 244 | 51.2% | +0.229% | +1.954% | -1.776% |
| 24h | 244 | 46.7% | +0.004% | +2.806% | -2.773% |
| 48h | 244 | 52.9% | +0.054% | +3.919% | -3.944% |
| 72h | 242 | 57.9% | +0.670% | +4.844% | -4.455% |
| 120h | 239 | 54.4% | +0.480% | +6.029% | -5.391% |
| 168h | 235 | 50.2% | -0.251% | +6.779% | -6.538% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| high | 1668.57 | 8.8 | 5 | +13.34% |
| high | 1844.37 | 8.0 | 5 | +25.28% |
| low | 1633.79 | 7.8 | 3 | +10.98% |
| high | 1656.67 | 6.6 | 4 | +12.53% |
| low | 1751.09 | 6.6 | 2 | +18.94% |
| low | 1652.14 | 6.5 | 6 | +12.22% |
| low | 1619.80 | 6.3 | 3 | +10.03% |
| high | 1466.48 | 6.0 | 6 | -0.39% |
| low | 1463.94 | 5.9 | 3 | -0.56% |
| low | 1734.07 | 5.9 | 2 | +17.79% |
| high | 1731.14 | 5.3 | 3 | +17.59% |
| low | 1537.06 | 5.1 | 2 | +4.41% |
| high | 1834.78 | 5.0 | 4 | +24.63% |
| low | 1811.18 | 4.9 | 2 | +23.03% |
| high | 1698.64 | 4.8 | 2 | +15.38% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
