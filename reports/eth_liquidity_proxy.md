# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-11-29T09:00:00+00:00; **9574** closed candles.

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

### All first fades — 1328 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1327 | 50.6% | +0.046% | +1.069% | -1.063% |
| 12h | 1325 | 50.9% | +0.035% | +1.536% | -1.547% |
| 24h | 1325 | 51.5% | +0.026% | +2.229% | -2.260% |
| 48h | 1323 | 51.0% | +0.000% | +3.235% | -3.330% |
| 72h | 1319 | 53.1% | +0.099% | +3.982% | -4.095% |
| 120h | 1313 | 52.0% | -0.051% | +5.261% | -5.295% |
| 168h | 1309 | 51.3% | -0.024% | +6.231% | -6.162% |

### First fades near liquidity — 1081 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1080 | 50.1% | +0.018% | +1.000% | -1.019% |
| 12h | 1078 | 51.2% | +0.006% | +1.456% | -1.504% |
| 24h | 1078 | 53.0% | +0.084% | +2.147% | -2.139% |
| 48h | 1076 | 51.5% | +0.062% | +3.155% | -3.179% |
| 72h | 1072 | 52.4% | +0.006% | +3.857% | -3.990% |
| 120h | 1066 | 51.7% | -0.140% | +5.131% | -5.249% |
| 168h | 1063 | 51.8% | +0.037% | +6.130% | -6.054% |

### First fades with liquidity sweep — 286 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 286 | 50.7% | +0.076% | +1.181% | -1.103% |
| 12h | 286 | 53.1% | +0.000% | +1.608% | -1.601% |
| 24h | 286 | 53.5% | +0.134% | +2.484% | -2.316% |
| 48h | 285 | 50.9% | +0.010% | +3.440% | -3.479% |
| 72h | 284 | 51.4% | -0.227% | +4.028% | -4.306% |
| 120h | 284 | 51.8% | -0.434% | +5.246% | -5.494% |
| 168h | 284 | 50.4% | -0.211% | +6.227% | -6.311% |

### Near or swept — 1098 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1097 | 50.3% | +0.025% | +1.011% | -1.018% |
| 12h | 1095 | 51.0% | -0.005% | +1.461% | -1.510% |
| 24h | 1095 | 52.9% | +0.068% | +2.148% | -2.155% |
| 48h | 1093 | 51.1% | +0.030% | +3.148% | -3.205% |
| 72h | 1089 | 52.2% | -0.021% | +3.848% | -4.030% |
| 120h | 1083 | 51.6% | -0.137% | +5.136% | -5.282% |
| 168h | 1080 | 51.7% | +0.056% | +6.157% | -6.081% |

### Away from liquidity — 230 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 230 | 51.7% | +0.145% | +1.350% | -1.279% |
| 12h | 230 | 50.4% | +0.225% | +1.893% | -1.719% |
| 24h | 230 | 45.2% | -0.176% | +2.617% | -2.763% |
| 48h | 230 | 50.4% | -0.139% | +3.648% | -3.923% |
| 72h | 230 | 57.4% | +0.665% | +4.613% | -4.402% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 229 | 49.3% | -0.405% | +6.582% | -6.547% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2407.38 | 23.5 | 11 | +48.45% |
| low | 2235.38 | 12.1 | 8 | +37.84% |
| high | 2445.95 | 8.4 | 5 | +50.83% |
| high | 1844.37 | 8.0 | 5 | +13.73% |
| low | 2280.48 | 8.0 | 2 | +40.62% |
| low | 1633.79 | 7.8 | 3 | +0.74% |
| high | 2276.12 | 7.0 | 3 | +40.35% |
| low | 2307.41 | 6.9 | 3 | +42.28% |
| low | 2251.24 | 6.9 | 4 | +38.82% |
| low | 2226.61 | 6.9 | 5 | +37.30% |
| low | 2209.38 | 6.9 | 4 | +36.24% |
| high | 2306.04 | 6.7 | 4 | +42.20% |
| low | 1751.09 | 6.6 | 2 | +7.98% |
| high | 2259.45 | 6.3 | 7 | +39.33% |
| high | 1656.74 | 5.9 | 3 | +2.16% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
