# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-21T08:00:00+00:00; **10101** closed candles.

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

### All first fades — 1399 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1398 | 50.9% | +0.042% | +1.089% | -1.084% |
| 12h | 1396 | 51.0% | +0.039% | +1.568% | -1.585% |
| 24h | 1394 | 51.8% | +0.053% | +2.288% | -2.299% |
| 48h | 1393 | 51.6% | +0.027% | +3.313% | -3.379% |
| 72h | 1391 | 53.6% | +0.102% | +4.091% | -4.187% |
| 120h | 1388 | 51.9% | -0.069% | +5.393% | -5.424% |
| 168h | 1381 | 51.0% | -0.078% | +6.353% | -6.354% |

### First fades near liquidity — 1136 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1135 | 50.2% | +0.005% | +1.010% | -1.041% |
| 12h | 1133 | 51.1% | +0.005% | +1.477% | -1.539% |
| 24h | 1131 | 52.9% | +0.067% | +2.167% | -2.186% |
| 48h | 1130 | 51.6% | +0.041% | +3.184% | -3.237% |
| 72h | 1128 | 52.8% | -0.012% | +3.921% | -4.102% |
| 120h | 1126 | 51.2% | -0.214% | +5.243% | -5.415% |
| 168h | 1120 | 51.3% | -0.077% | +6.233% | -6.313% |

### First fades with liquidity sweep — 302 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 302 | 51.3% | +0.078% | +1.183% | -1.109% |
| 12h | 301 | 52.8% | +0.001% | +1.623% | -1.621% |
| 24h | 301 | 53.2% | +0.124% | +2.479% | -2.367% |
| 48h | 301 | 51.2% | +0.021% | +3.465% | -3.496% |
| 72h | 301 | 52.5% | -0.223% | +4.090% | -4.402% |
| 120h | 301 | 50.8% | -0.550% | +5.329% | -5.670% |
| 168h | 300 | 49.0% | -0.334% | +6.283% | -6.608% |

### Near or swept — 1153 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1152 | 50.4% | +0.012% | +1.020% | -1.039% |
| 12h | 1150 | 50.9% | -0.006% | +1.482% | -1.545% |
| 24h | 1148 | 52.8% | +0.052% | +2.168% | -2.201% |
| 48h | 1147 | 51.3% | +0.010% | +3.177% | -3.260% |
| 72h | 1145 | 52.6% | -0.038% | +3.912% | -4.138% |
| 120h | 1143 | 51.1% | -0.210% | +5.246% | -5.445% |
| 168h | 1137 | 51.2% | -0.057% | +6.257% | -6.334% |

### Away from liquidity — 246 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 246 | 53.3% | +0.185% | +1.411% | -1.295% |
| 12h | 246 | 51.6% | +0.248% | +1.969% | -1.771% |
| 24h | 246 | 47.2% | +0.057% | +2.846% | -2.759% |
| 48h | 246 | 53.3% | +0.107% | +3.951% | -3.935% |
| 72h | 246 | 58.5% | +0.751% | +4.923% | -4.412% |
| 120h | 245 | 55.5% | +0.586% | +6.078% | -5.326% |
| 168h | 244 | 50.4% | -0.174% | +6.801% | -6.449% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | -1.71% |
| high | 1668.57 | 8.8 | 5 | +11.97% |
| high | 1844.37 | 8.0 | 5 | +23.77% |
| low | 1633.79 | 7.8 | 3 | +9.64% |
| low | 1301.96 | 7.0 | 2 | -12.63% |
| high | 1496.10 | 6.9 | 3 | +0.40% |
| low | 1536.36 | 6.8 | 3 | +3.10% |
| high | 1656.67 | 6.6 | 4 | +11.17% |
| high | 1466.87 | 6.5 | 7 | -1.56% |
| low | 1652.14 | 6.5 | 6 | +10.87% |
| low | 1619.80 | 6.3 | 3 | +8.70% |
| high | 1731.14 | 5.3 | 3 | +16.17% |
| low | 1367.89 | 5.3 | 2 | -8.21% |
| high | 1586.11 | 5.3 | 2 | +6.44% |
| high | 1487.78 | 5.1 | 4 | -0.16% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
