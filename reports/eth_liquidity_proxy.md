# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-11-30T10:00:00+00:00; **9599** closed candles.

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

### All first fades — 1333 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1332 | 50.7% | +0.047% | +1.072% | -1.063% |
| 12h | 1332 | 50.9% | +0.035% | +1.537% | -1.549% |
| 24h | 1328 | 51.7% | +0.029% | +2.229% | -2.261% |
| 48h | 1325 | 51.0% | +0.001% | +3.232% | -3.330% |
| 72h | 1323 | 53.1% | +0.105% | +3.986% | -4.091% |
| 120h | 1316 | 52.1% | -0.051% | +5.261% | -5.292% |
| 168h | 1311 | 51.3% | -0.018% | +6.232% | -6.164% |

### First fades near liquidity — 1086 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1085 | 50.2% | +0.020% | +1.004% | -1.019% |
| 12h | 1085 | 51.2% | +0.006% | +1.458% | -1.507% |
| 24h | 1081 | 53.1% | +0.087% | +2.147% | -2.140% |
| 48h | 1078 | 51.5% | +0.063% | +3.151% | -3.180% |
| 72h | 1076 | 52.5% | +0.015% | +3.863% | -3.986% |
| 120h | 1069 | 51.7% | -0.140% | +5.131% | -5.245% |
| 168h | 1065 | 51.9% | +0.045% | +6.131% | -6.056% |

### First fades with liquidity sweep — 287 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 287 | 50.9% | +0.079% | +1.183% | -1.100% |
| 12h | 287 | 53.0% | +0.000% | +1.609% | -1.603% |
| 24h | 286 | 53.5% | +0.134% | +2.484% | -2.316% |
| 48h | 286 | 50.7% | +0.009% | +3.429% | -3.481% |
| 72h | 285 | 51.6% | -0.210% | +4.039% | -4.292% |
| 120h | 284 | 51.8% | -0.434% | +5.246% | -5.494% |
| 168h | 284 | 50.4% | -0.211% | +6.227% | -6.311% |

### Near or swept — 1103 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1102 | 50.5% | +0.027% | +1.014% | -1.018% |
| 12h | 1102 | 51.0% | -0.004% | +1.463% | -1.514% |
| 24h | 1098 | 53.0% | +0.071% | +2.148% | -2.156% |
| 48h | 1095 | 51.1% | +0.030% | +3.144% | -3.206% |
| 72h | 1093 | 52.2% | -0.013% | +3.854% | -4.026% |
| 120h | 1086 | 51.7% | -0.136% | +5.137% | -5.278% |
| 168h | 1082 | 51.8% | +0.064% | +6.158% | -6.083% |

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
| low | 2407.38 | 23.5 | 11 | +44.53% |
| low | 2235.38 | 12.1 | 8 | +34.20% |
| high | 2445.95 | 8.4 | 5 | +46.85% |
| high | 1844.37 | 8.0 | 5 | +10.73% |
| low | 2280.48 | 8.0 | 2 | +36.91% |
| low | 1633.79 | 7.8 | 3 | -1.91% |
| high | 2276.12 | 7.0 | 3 | +36.65% |
| low | 2307.41 | 6.9 | 3 | +38.53% |
| low | 2251.24 | 6.9 | 4 | +35.16% |
| low | 2226.61 | 6.9 | 5 | +33.68% |
| low | 2209.38 | 6.9 | 4 | +32.64% |
| high | 2306.04 | 6.7 | 4 | +38.45% |
| high | 1656.67 | 6.6 | 4 | -0.54% |
| low | 1751.09 | 6.6 | 2 | +5.13% |
| high | 2259.45 | 6.3 | 7 | +35.65% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
