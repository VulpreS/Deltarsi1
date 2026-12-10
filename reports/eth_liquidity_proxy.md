# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-10T15:00:00+00:00; **9844** closed candles.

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

### All first fades — 1364 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1363 | 50.8% | +0.049% | +1.090% | -1.075% |
| 12h | 1363 | 51.1% | +0.046% | +1.564% | -1.569% |
| 24h | 1361 | 51.8% | +0.048% | +2.279% | -2.291% |
| 48h | 1358 | 51.3% | +0.016% | +3.289% | -3.373% |
| 72h | 1354 | 53.1% | +0.066% | +4.042% | -4.182% |
| 120h | 1349 | 51.9% | -0.079% | +5.345% | -5.412% |
| 168h | 1345 | 51.3% | -0.080% | +6.296% | -6.335% |

### First fades near liquidity — 1103 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1102 | 50.2% | +0.015% | +1.010% | -1.028% |
| 12h | 1102 | 51.4% | +0.017% | +1.474% | -1.518% |
| 24h | 1102 | 53.1% | +0.075% | +2.166% | -2.169% |
| 48h | 1100 | 51.4% | +0.046% | +3.162% | -3.220% |
| 72h | 1098 | 52.4% | -0.037% | +3.883% | -4.083% |
| 120h | 1097 | 51.4% | -0.198% | +5.191% | -5.384% |
| 168h | 1097 | 51.9% | -0.033% | +6.210% | -6.262% |

### First fades with liquidity sweep — 294 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 293 | 51.2% | +0.094% | +1.195% | -1.096% |
| 12h | 293 | 53.2% | +0.017% | +1.639% | -1.605% |
| 24h | 293 | 53.6% | +0.131% | +2.503% | -2.353% |
| 48h | 292 | 50.7% | -0.008% | +3.456% | -3.518% |
| 72h | 291 | 51.2% | -0.326% | +4.046% | -4.432% |
| 120h | 291 | 51.5% | -0.526% | +5.289% | -5.670% |
| 168h | 291 | 49.8% | -0.289% | +6.271% | -6.542% |

### Near or swept — 1120 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1119 | 50.4% | +0.022% | +1.020% | -1.026% |
| 12h | 1119 | 51.1% | +0.006% | +1.479% | -1.524% |
| 24h | 1119 | 53.0% | +0.060% | +2.167% | -2.184% |
| 48h | 1117 | 51.0% | +0.015% | +3.155% | -3.245% |
| 72h | 1115 | 52.1% | -0.064% | +3.874% | -4.120% |
| 120h | 1114 | 51.3% | -0.194% | +5.195% | -5.415% |
| 168h | 1114 | 51.7% | -0.013% | +6.235% | -6.285% |

### Away from liquidity — 244 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 244 | 52.9% | +0.176% | +1.409% | -1.297% |
| 12h | 244 | 51.2% | +0.229% | +1.954% | -1.776% |
| 24h | 242 | 46.3% | -0.010% | +2.800% | -2.789% |
| 48h | 241 | 52.3% | +0.020% | +3.909% | -3.968% |
| 72h | 239 | 57.7% | +0.672% | +4.826% | -4.472% |
| 120h | 235 | 54.5% | +0.470% | +6.055% | -5.398% |
| 168h | 231 | 49.4% | -0.399% | +6.592% | -6.579% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| high | 1668.57 | 8.8 | 5 | +14.51% |
| high | 1844.37 | 8.0 | 5 | +26.58% |
| low | 1633.79 | 7.8 | 3 | +12.12% |
| high | 1656.67 | 6.6 | 4 | +13.69% |
| low | 1751.09 | 6.6 | 2 | +20.17% |
| low | 1652.14 | 6.5 | 6 | +13.38% |
| low | 1619.80 | 6.3 | 3 | +11.16% |
| low | 1734.07 | 5.9 | 2 | +19.01% |
| high | 2107.40 | 5.9 | 2 | +44.63% |
| high | 1731.14 | 5.3 | 3 | +18.81% |
| low | 1537.06 | 5.1 | 2 | +5.49% |
| high | 1834.78 | 5.0 | 4 | +25.92% |
| low | 1464.64 | 5.0 | 2 | +0.52% |
| low | 1811.18 | 4.9 | 2 | +24.30% |
| high | 1698.64 | 4.8 | 2 | +16.58% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
