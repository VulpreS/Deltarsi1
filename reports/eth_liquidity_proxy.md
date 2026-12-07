# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-07T10:00:00+00:00; **9767** closed candles.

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

### All first fades — 1354 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1352 | 50.7% | +0.046% | +1.083% | -1.072% |
| 12h | 1352 | 51.0% | +0.040% | +1.556% | -1.568% |
| 24h | 1350 | 51.7% | +0.036% | +2.269% | -2.289% |
| 48h | 1348 | 51.0% | +0.001% | +3.270% | -3.371% |
| 72h | 1347 | 53.1% | +0.064% | +4.031% | -4.174% |
| 120h | 1339 | 51.9% | -0.072% | +5.306% | -5.348% |
| 168h | 1333 | 51.5% | -0.034% | +6.276% | -6.223% |

### First fades near liquidity — 1098 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1098 | 50.2% | +0.014% | +1.007% | -1.028% |
| 12h | 1098 | 51.4% | +0.015% | +1.469% | -1.517% |
| 24h | 1098 | 53.0% | +0.068% | +2.156% | -2.170% |
| 48h | 1097 | 51.4% | +0.051% | +3.161% | -3.214% |
| 72h | 1097 | 52.4% | -0.035% | +3.886% | -4.080% |
| 120h | 1092 | 51.6% | -0.163% | +5.190% | -5.314% |
| 168h | 1086 | 52.1% | +0.019% | +6.185% | -6.136% |

### First fades with liquidity sweep — 291 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 291 | 50.9% | +0.083% | +1.185% | -1.100% |
| 12h | 291 | 52.9% | +0.004% | +1.619% | -1.612% |
| 24h | 291 | 53.3% | +0.118% | +2.485% | -2.364% |
| 48h | 291 | 50.9% | +0.006% | +3.456% | -3.510% |
| 72h | 291 | 51.2% | -0.326% | +4.046% | -4.432% |
| 120h | 289 | 51.9% | -0.440% | +5.320% | -5.532% |
| 168h | 287 | 50.2% | -0.246% | +6.239% | -6.372% |

### Near or swept — 1115 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1115 | 50.4% | +0.022% | +1.017% | -1.026% |
| 12h | 1115 | 51.1% | +0.004% | +1.474% | -1.524% |
| 24h | 1115 | 52.9% | +0.052% | +2.157% | -2.185% |
| 48h | 1114 | 51.1% | +0.020% | +3.153% | -3.239% |
| 72h | 1114 | 52.2% | -0.062% | +3.877% | -4.117% |
| 120h | 1109 | 51.5% | -0.160% | +5.194% | -5.346% |
| 168h | 1103 | 51.9% | +0.038% | +6.211% | -6.161% |

### Away from liquidity — 239 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 237 | 52.3% | +0.158% | +1.393% | -1.287% |
| 12h | 237 | 50.6% | +0.209% | +1.943% | -1.778% |
| 24h | 235 | 46.0% | -0.040% | +2.798% | -2.780% |
| 48h | 234 | 50.9% | -0.086% | +3.822% | -4.000% |
| 72h | 233 | 57.5% | +0.666% | +4.764% | -4.445% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2235.38 | 12.1 | 8 | +50.63% |
| high | 1668.57 | 8.8 | 5 | +12.44% |
| high | 1844.37 | 8.0 | 5 | +24.28% |
| low | 1633.79 | 7.8 | 3 | +10.09% |
| low | 2226.61 | 6.9 | 5 | +50.04% |
| high | 1656.67 | 6.6 | 4 | +11.64% |
| low | 1751.09 | 6.6 | 2 | +18.00% |
| low | 1652.14 | 6.5 | 6 | +11.33% |
| low | 1619.80 | 6.3 | 3 | +9.15% |
| low | 1734.07 | 5.9 | 2 | +16.85% |
| high | 2107.40 | 5.9 | 2 | +42.01% |
| high | 1731.14 | 5.3 | 3 | +16.65% |
| low | 1537.06 | 5.1 | 2 | +3.58% |
| high | 1834.78 | 5.0 | 4 | +23.64% |
| low | 1811.18 | 4.9 | 2 | +22.05% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
