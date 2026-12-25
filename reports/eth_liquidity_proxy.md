# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-25T08:00:00+00:00; **10197** closed candles.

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

### All first fades — 1409 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1409 | 51.0% | +0.038% | +1.090% | -1.090% |
| 12h | 1408 | 50.9% | +0.035% | +1.570% | -1.592% |
| 24h | 1407 | 51.6% | +0.042% | +2.289% | -2.311% |
| 48h | 1406 | 51.7% | +0.019% | +3.317% | -3.392% |
| 72h | 1403 | 53.7% | +0.119% | +4.103% | -4.184% |
| 120h | 1394 | 52.0% | -0.061% | +5.402% | -5.421% |
| 168h | 1391 | 51.1% | -0.079% | +6.372% | -6.376% |

### First fades near liquidity — 1144 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1144 | 50.2% | -0.002% | +1.011% | -1.047% |
| 12h | 1143 | 50.8% | -0.005% | +1.478% | -1.549% |
| 24h | 1142 | 52.5% | +0.050% | +2.166% | -2.203% |
| 48h | 1142 | 51.7% | +0.031% | +3.189% | -3.254% |
| 72h | 1140 | 52.9% | +0.011% | +3.938% | -4.100% |
| 120h | 1131 | 51.3% | -0.212% | +5.243% | -5.417% |
| 168h | 1128 | 51.3% | -0.097% | +6.239% | -6.346% |

### First fades with liquidity sweep — 304 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 304 | 51.0% | +0.056% | +1.181% | -1.130% |
| 12h | 304 | 52.6% | -0.009% | +1.622% | -1.645% |
| 24h | 304 | 53.0% | +0.113% | +2.484% | -2.390% |
| 48h | 304 | 51.3% | +0.019% | +3.462% | -3.515% |
| 72h | 303 | 52.5% | -0.198% | +4.102% | -4.397% |
| 120h | 301 | 50.8% | -0.550% | +5.329% | -5.670% |
| 168h | 301 | 49.2% | -0.324% | +6.293% | -6.619% |

### Near or swept — 1161 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1161 | 50.4% | +0.005% | +1.021% | -1.046% |
| 12h | 1160 | 50.6% | -0.015% | +1.483% | -1.554% |
| 24h | 1159 | 52.5% | +0.035% | +2.167% | -2.217% |
| 48h | 1159 | 51.3% | +0.001% | +3.181% | -3.277% |
| 72h | 1157 | 52.6% | -0.015% | +3.929% | -4.135% |
| 120h | 1148 | 51.2% | -0.208% | +5.246% | -5.446% |
| 168h | 1145 | 51.2% | -0.077% | +6.263% | -6.367% |

### Away from liquidity — 248 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 248 | 53.6% | +0.195% | +1.416% | -1.297% |
| 12h | 248 | 52.0% | +0.266% | +1.978% | -1.768% |
| 24h | 248 | 47.6% | +0.071% | +2.862% | -2.748% |
| 48h | 247 | 53.4% | +0.107% | +3.953% | -3.933% |
| 72h | 246 | 58.5% | +0.751% | +4.923% | -4.412% |
| 120h | 246 | 55.7% | +0.624% | +6.128% | -5.305% |
| 168h | 246 | 50.8% | -0.088% | +6.883% | -6.419% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.42 | 11.2 | 6 | -8.09% |
| high | 1585.45 | 9.3 | 3 | -0.50% |
| high | 1668.57 | 8.8 | 5 | +4.72% |
| high | 1496.09 | 7.9 | 4 | -6.11% |
| low | 1633.79 | 7.8 | 3 | +2.54% |
| low | 1301.96 | 7.0 | 2 | -18.29% |
| low | 1536.36 | 6.8 | 3 | -3.58% |
| high | 1656.67 | 6.6 | 4 | +3.97% |
| high | 1466.87 | 6.5 | 7 | -7.94% |
| low | 1652.14 | 6.5 | 6 | +3.69% |
| high | 1487.24 | 6.4 | 5 | -6.66% |
| low | 1619.80 | 6.3 | 3 | +1.66% |
| low | 1448.52 | 6.2 | 4 | -9.09% |
| high | 1541.00 | 5.5 | 2 | -3.29% |
| high | 1731.14 | 5.3 | 3 | +8.65% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
