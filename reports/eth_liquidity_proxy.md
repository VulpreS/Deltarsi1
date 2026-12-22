# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-22T08:00:00+00:00; **10125** closed candles.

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

### All first fades — 1403 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1402 | 50.9% | +0.042% | +1.089% | -1.085% |
| 12h | 1401 | 50.8% | +0.032% | +1.564% | -1.589% |
| 24h | 1399 | 51.6% | +0.038% | +2.281% | -2.309% |
| 48h | 1394 | 51.6% | +0.023% | +3.313% | -3.381% |
| 72h | 1393 | 53.7% | +0.108% | +4.097% | -4.182% |
| 120h | 1390 | 51.9% | -0.066% | +5.399% | -5.426% |
| 168h | 1386 | 51.2% | -0.065% | +6.368% | -6.365% |

### First fades near liquidity — 1140 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1139 | 50.2% | +0.004% | +1.011% | -1.042% |
| 12h | 1138 | 50.9% | -0.004% | +1.474% | -1.545% |
| 24h | 1136 | 52.6% | +0.049% | +2.160% | -2.198% |
| 48h | 1131 | 51.5% | +0.036% | +3.183% | -3.239% |
| 72h | 1130 | 52.9% | -0.004% | +3.929% | -4.096% |
| 120h | 1127 | 51.1% | -0.218% | +5.238% | -5.422% |
| 168h | 1124 | 51.5% | -0.068% | +6.244% | -6.327% |

### First fades with liquidity sweep — 303 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 302 | 51.3% | +0.078% | +1.183% | -1.109% |
| 12h | 302 | 52.6% | -0.008% | +1.619% | -1.626% |
| 24h | 302 | 53.0% | +0.111% | +2.473% | -2.376% |
| 48h | 301 | 51.2% | +0.021% | +3.465% | -3.496% |
| 72h | 301 | 52.5% | -0.223% | +4.090% | -4.402% |
| 120h | 301 | 50.8% | -0.550% | +5.329% | -5.670% |
| 168h | 301 | 49.2% | -0.324% | +6.293% | -6.619% |

### Near or swept — 1157 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1156 | 50.4% | +0.011% | +1.020% | -1.040% |
| 12h | 1155 | 50.6% | -0.014% | +1.478% | -1.551% |
| 24h | 1153 | 52.6% | +0.034% | +2.161% | -2.212% |
| 48h | 1148 | 51.2% | +0.005% | +3.176% | -3.263% |
| 72h | 1147 | 52.7% | -0.030% | +3.920% | -4.132% |
| 120h | 1144 | 51.0% | -0.214% | +5.242% | -5.451% |
| 168h | 1141 | 51.4% | -0.049% | +6.268% | -6.348% |

### Away from liquidity — 246 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 246 | 53.3% | +0.185% | +1.411% | -1.295% |
| 12h | 246 | 51.6% | +0.248% | +1.969% | -1.771% |
| 24h | 246 | 47.2% | +0.057% | +2.846% | -2.759% |
| 48h | 246 | 53.3% | +0.107% | +3.951% | -3.935% |
| 72h | 246 | 58.5% | +0.751% | +4.923% | -4.412% |
| 120h | 246 | 55.7% | +0.624% | +6.128% | -5.305% |
| 168h | 245 | 50.6% | -0.140% | +6.836% | -6.445% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | -0.72% |
| high | 1668.57 | 8.8 | 5 | +13.09% |
| high | 1844.37 | 8.0 | 5 | +25.01% |
| high | 1496.09 | 7.9 | 4 | +1.40% |
| low | 1633.79 | 7.8 | 3 | +10.74% |
| low | 1301.96 | 7.0 | 2 | -11.76% |
| low | 1536.36 | 6.8 | 3 | +4.13% |
| high | 1656.67 | 6.6 | 4 | +12.29% |
| high | 1466.87 | 6.5 | 7 | -0.58% |
| low | 1652.14 | 6.5 | 6 | +11.98% |
| low | 1619.80 | 6.3 | 3 | +9.79% |
| high | 1731.14 | 5.3 | 3 | +17.33% |
| low | 1367.89 | 5.3 | 2 | -7.29% |
| high | 1586.11 | 5.3 | 2 | +7.50% |
| high | 1487.78 | 5.1 | 4 | +0.84% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
