# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-26T07:00:00+00:00; **10220** closed candles.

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

### All first fades — 1414 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1413 | 51.0% | +0.038% | +1.090% | -1.090% |
| 12h | 1412 | 50.8% | +0.035% | +1.569% | -1.594% |
| 24h | 1409 | 51.6% | +0.041% | +2.288% | -2.313% |
| 48h | 1407 | 51.7% | +0.022% | +3.319% | -3.391% |
| 72h | 1406 | 53.6% | +0.110% | +4.100% | -4.191% |
| 120h | 1399 | 52.2% | -0.051% | +5.403% | -5.423% |
| 168h | 1393 | 51.2% | -0.073% | +6.377% | -6.370% |

### First fades near liquidity — 1149 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1148 | 50.2% | -0.002% | +1.011% | -1.048% |
| 12h | 1147 | 50.8% | -0.004% | +1.477% | -1.551% |
| 24h | 1144 | 52.5% | +0.049% | +2.165% | -2.206% |
| 48h | 1142 | 51.7% | +0.031% | +3.189% | -3.254% |
| 72h | 1142 | 52.8% | +0.002% | +3.934% | -4.108% |
| 120h | 1136 | 51.5% | -0.200% | +5.245% | -5.419% |
| 168h | 1130 | 51.4% | -0.089% | +6.245% | -6.338% |

### First fades with liquidity sweep — 306 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 305 | 51.1% | +0.061% | +1.184% | -1.128% |
| 12h | 304 | 52.6% | -0.009% | +1.622% | -1.645% |
| 24h | 304 | 53.0% | +0.113% | +2.484% | -2.390% |
| 48h | 304 | 51.3% | +0.019% | +3.462% | -3.515% |
| 72h | 304 | 52.3% | -0.222% | +4.091% | -4.417% |
| 120h | 302 | 51.0% | -0.537% | +5.330% | -5.671% |
| 168h | 301 | 49.2% | -0.324% | +6.293% | -6.619% |

### Near or swept — 1166 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1165 | 50.4% | +0.005% | +1.021% | -1.046% |
| 12h | 1164 | 50.6% | -0.014% | +1.482% | -1.557% |
| 24h | 1161 | 52.5% | +0.035% | +2.166% | -2.219% |
| 48h | 1159 | 51.3% | +0.001% | +3.181% | -3.277% |
| 72h | 1159 | 52.5% | -0.024% | +3.925% | -4.143% |
| 120h | 1153 | 51.4% | -0.195% | +5.248% | -5.448% |
| 168h | 1147 | 51.3% | -0.070% | +6.269% | -6.359% |

### Away from liquidity — 248 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 248 | 53.6% | +0.195% | +1.416% | -1.297% |
| 12h | 248 | 52.0% | +0.266% | +1.978% | -1.768% |
| 24h | 248 | 47.6% | +0.071% | +2.862% | -2.748% |
| 48h | 248 | 53.6% | +0.120% | +3.964% | -3.920% |
| 72h | 247 | 58.3% | +0.739% | +4.920% | -4.414% |
| 120h | 246 | 55.7% | +0.624% | +6.128% | -5.305% |
| 168h | 246 | 50.8% | -0.088% | +6.883% | -6.419% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.42 | 11.2 | 6 | -6.60% |
| high | 1585.45 | 9.3 | 3 | +1.12% |
| high | 1668.57 | 8.8 | 5 | +6.42% |
| high | 1496.09 | 7.9 | 4 | -4.58% |
| low | 1633.79 | 7.8 | 3 | +4.20% |
| low | 1301.96 | 7.0 | 2 | -16.96% |
| low | 1536.36 | 6.8 | 3 | -2.01% |
| high | 1656.67 | 6.6 | 4 | +5.66% |
| high | 1466.87 | 6.5 | 7 | -6.44% |
| low | 1652.14 | 6.5 | 6 | +5.37% |
| high | 1487.24 | 6.4 | 5 | -5.14% |
| low | 1619.80 | 6.3 | 3 | +3.31% |
| low | 1448.52 | 6.2 | 4 | -7.61% |
| high | 1604.00 | 5.6 | 2 | +2.30% |
| high | 1541.00 | 5.5 | 2 | -1.72% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
