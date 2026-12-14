# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-14T16:00:00+00:00; **9941** closed candles.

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

### All first fades — 1384 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1382 | 50.9% | +0.047% | +1.085% | -1.075% |
| 12h | 1381 | 51.0% | +0.043% | +1.555% | -1.568% |
| 24h | 1378 | 51.8% | +0.051% | +2.270% | -2.286% |
| 48h | 1374 | 51.6% | +0.033% | +3.290% | -3.358% |
| 72h | 1369 | 53.5% | +0.077% | +4.051% | -4.166% |
| 120h | 1361 | 52.0% | -0.066% | +5.343% | -5.402% |
| 168h | 1354 | 51.4% | -0.059% | +6.320% | -6.327% |

### First fades near liquidity — 1123 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1121 | 50.2% | +0.013% | +1.005% | -1.028% |
| 12h | 1120 | 51.2% | +0.014% | +1.465% | -1.517% |
| 24h | 1117 | 53.0% | +0.076% | +2.154% | -2.166% |
| 48h | 1113 | 51.7% | +0.060% | +3.161% | -3.207% |
| 72h | 1108 | 52.8% | -0.028% | +3.887% | -4.073% |
| 120h | 1102 | 51.5% | -0.193% | +5.190% | -5.380% |
| 168h | 1098 | 51.8% | -0.037% | +6.205% | -6.265% |

### First fades with liquidity sweep — 301 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 300 | 51.7% | +0.087% | +1.185% | -1.102% |
| 12h | 300 | 53.0% | +0.015% | +1.623% | -1.607% |
| 24h | 298 | 53.0% | +0.119% | +2.476% | -2.362% |
| 48h | 298 | 51.0% | +0.005% | +3.437% | -3.502% |
| 72h | 297 | 52.2% | -0.301% | +4.035% | -4.413% |
| 120h | 293 | 51.5% | -0.515% | +5.289% | -5.658% |
| 168h | 291 | 49.8% | -0.289% | +6.271% | -6.542% |

### Near or swept — 1140 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1138 | 50.4% | +0.020% | +1.015% | -1.027% |
| 12h | 1137 | 50.9% | +0.003% | +1.470% | -1.524% |
| 24h | 1134 | 52.9% | +0.061% | +2.155% | -2.181% |
| 48h | 1130 | 51.3% | +0.028% | +3.154% | -3.232% |
| 72h | 1125 | 52.5% | -0.054% | +3.878% | -4.110% |
| 120h | 1119 | 51.4% | -0.189% | +5.194% | -5.411% |
| 168h | 1115 | 51.7% | -0.017% | +6.230% | -6.287% |

### Away from liquidity — 244 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 244 | 52.9% | +0.176% | +1.409% | -1.297% |
| 12h | 244 | 51.2% | +0.229% | +1.954% | -1.776% |
| 24h | 244 | 46.7% | +0.004% | +2.806% | -2.773% |
| 48h | 244 | 52.9% | +0.054% | +3.919% | -3.944% |
| 72h | 244 | 58.2% | +0.682% | +4.849% | -4.426% |
| 120h | 242 | 55.0% | +0.502% | +6.032% | -5.363% |
| 168h | 239 | 50.2% | -0.254% | +6.741% | -6.512% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | +1.11% |
| high | 1668.57 | 8.8 | 5 | +15.18% |
| high | 1844.37 | 8.0 | 5 | +27.32% |
| low | 1633.79 | 7.8 | 3 | +12.78% |
| high | 1496.10 | 6.9 | 3 | +3.28% |
| high | 1656.67 | 6.6 | 4 | +14.36% |
| low | 1751.09 | 6.6 | 2 | +20.88% |
| high | 1466.87 | 6.5 | 7 | +1.26% |
| low | 1652.14 | 6.5 | 6 | +14.05% |
| low | 1619.80 | 6.3 | 3 | +11.82% |
| low | 1734.07 | 5.9 | 2 | +19.70% |
| high | 1731.14 | 5.3 | 3 | +19.50% |
| high | 1487.78 | 5.1 | 4 | +2.70% |
| low | 1537.06 | 5.1 | 2 | +6.10% |
| high | 1834.78 | 5.0 | 4 | +26.66% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
