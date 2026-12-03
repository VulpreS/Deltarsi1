# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-02T23:00:00+00:00; **9660** closed candles.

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

### All first fades — 1343 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1341 | 50.8% | +0.051% | +1.075% | -1.061% |
| 12h | 1340 | 51.1% | +0.044% | +1.543% | -1.546% |
| 24h | 1338 | 51.8% | +0.033% | +2.236% | -2.256% |
| 48h | 1335 | 51.1% | +0.010% | +3.234% | -3.324% |
| 72h | 1332 | 53.2% | +0.109% | +3.985% | -4.084% |
| 120h | 1324 | 52.1% | -0.049% | +5.261% | -5.280% |
| 168h | 1318 | 51.6% | -0.007% | +6.229% | -6.150% |

### First fades near liquidity — 1096 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1094 | 50.4% | +0.025% | +1.008% | -1.017% |
| 12h | 1093 | 51.5% | +0.017% | +1.465% | -1.503% |
| 24h | 1091 | 53.3% | +0.092% | +2.156% | -2.135% |
| 48h | 1088 | 51.6% | +0.073% | +3.156% | -3.174% |
| 72h | 1085 | 52.6% | +0.021% | +3.862% | -3.978% |
| 120h | 1077 | 51.8% | -0.136% | +5.133% | -5.230% |
| 168h | 1071 | 52.2% | +0.053% | +6.126% | -6.044% |

### First fades with liquidity sweep — 291 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 290 | 51.0% | +0.085% | +1.186% | -1.098% |
| 12h | 289 | 53.3% | +0.023% | +1.625% | -1.596% |
| 24h | 289 | 53.6% | +0.148% | +2.497% | -2.302% |
| 48h | 288 | 51.0% | +0.028% | +3.440% | -3.468% |
| 72h | 287 | 51.6% | -0.211% | +4.031% | -4.283% |
| 120h | 286 | 52.1% | -0.418% | +5.247% | -5.470% |
| 168h | 284 | 50.4% | -0.211% | +6.227% | -6.311% |

### Near or swept — 1113 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1111 | 50.6% | +0.032% | +1.018% | -1.016% |
| 12h | 1110 | 51.3% | +0.006% | +1.470% | -1.510% |
| 24h | 1108 | 53.2% | +0.077% | +2.157% | -2.151% |
| 48h | 1105 | 51.2% | +0.041% | +3.148% | -3.199% |
| 72h | 1102 | 52.4% | -0.007% | +3.853% | -4.017% |
| 120h | 1094 | 51.7% | -0.133% | +5.138% | -5.264% |
| 168h | 1088 | 52.0% | +0.071% | +6.153% | -6.071% |

### Away from liquidity — 230 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 230 | 51.7% | +0.145% | +1.350% | -1.279% |
| 12h | 230 | 50.4% | +0.225% | +1.893% | -1.719% |
| 24h | 230 | 45.2% | -0.176% | +2.617% | -2.763% |
| 48h | 230 | 50.4% | -0.139% | +3.648% | -3.923% |
| 72h | 230 | 57.4% | +0.665% | +4.613% | -4.402% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2407.38 | 23.5 | 11 | +46.15% |
| low | 2235.38 | 12.1 | 8 | +35.71% |
| high | 2445.95 | 8.4 | 5 | +48.49% |
| high | 1844.37 | 8.0 | 5 | +11.97% |
| low | 1633.79 | 7.8 | 3 | -0.81% |
| low | 2307.41 | 6.9 | 3 | +40.08% |
| low | 2226.61 | 6.9 | 5 | +35.18% |
| low | 2209.38 | 6.9 | 4 | +34.13% |
| high | 2306.04 | 6.7 | 4 | +40.00% |
| high | 1656.67 | 6.6 | 4 | +0.58% |
| low | 1751.09 | 6.6 | 2 | +6.31% |
| low | 1652.14 | 6.5 | 6 | +0.30% |
| high | 1669.26 | 6.5 | 3 | +1.34% |
| high | 2259.45 | 6.3 | 7 | +37.17% |
| low | 1619.80 | 6.3 | 3 | -1.66% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
