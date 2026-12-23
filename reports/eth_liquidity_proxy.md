# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-23T07:00:00+00:00; **10148** closed candles.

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

### All first fades — 1406 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1405 | 50.9% | +0.038% | +1.090% | -1.090% |
| 12h | 1404 | 50.8% | +0.031% | +1.566% | -1.594% |
| 24h | 1402 | 51.6% | +0.040% | +2.283% | -2.309% |
| 48h | 1399 | 51.6% | +0.018% | +3.308% | -3.390% |
| 72h | 1394 | 53.7% | +0.107% | +4.096% | -4.183% |
| 120h | 1391 | 51.9% | -0.065% | +5.398% | -5.427% |
| 168h | 1388 | 51.2% | -0.077% | +6.369% | -6.375% |

### First fades near liquidity — 1142 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1141 | 50.1% | -0.002% | +1.010% | -1.048% |
| 12h | 1141 | 50.8% | -0.005% | +1.476% | -1.550% |
| 24h | 1139 | 52.6% | +0.050% | +2.162% | -2.199% |
| 48h | 1136 | 51.6% | +0.029% | +3.178% | -3.251% |
| 72h | 1131 | 52.9% | -0.005% | +3.928% | -4.098% |
| 120h | 1128 | 51.2% | -0.218% | +5.238% | -5.424% |
| 168h | 1126 | 51.4% | -0.083% | +6.246% | -6.338% |

### First fades with liquidity sweep — 304 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 304 | 51.0% | +0.056% | +1.181% | -1.130% |
| 12h | 304 | 52.6% | -0.009% | +1.622% | -1.645% |
| 24h | 302 | 53.0% | +0.111% | +2.473% | -2.376% |
| 48h | 302 | 51.3% | +0.023% | +3.457% | -3.504% |
| 72h | 301 | 52.5% | -0.223% | +4.090% | -4.402% |
| 120h | 301 | 50.8% | -0.550% | +5.329% | -5.670% |
| 168h | 301 | 49.2% | -0.324% | +6.293% | -6.619% |

### Near or swept — 1159 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1158 | 50.3% | +0.006% | +1.020% | -1.046% |
| 12h | 1158 | 50.6% | -0.015% | +1.480% | -1.556% |
| 24h | 1156 | 52.5% | +0.036% | +2.163% | -2.213% |
| 48h | 1153 | 51.3% | -0.001% | +3.171% | -3.274% |
| 72h | 1148 | 52.6% | -0.031% | +3.919% | -4.134% |
| 120h | 1145 | 51.1% | -0.213% | +5.242% | -5.453% |
| 168h | 1143 | 51.3% | -0.063% | +6.269% | -6.359% |

### Away from liquidity — 247 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 247 | 53.4% | +0.192% | +1.417% | -1.299% |
| 12h | 246 | 51.6% | +0.248% | +1.969% | -1.771% |
| 24h | 246 | 47.2% | +0.057% | +2.846% | -2.759% |
| 48h | 246 | 53.3% | +0.107% | +3.951% | -3.935% |
| 72h | 246 | 58.5% | +0.751% | +4.923% | -4.412% |
| 120h | 246 | 55.7% | +0.624% | +6.128% | -5.305% |
| 168h | 245 | 50.6% | -0.140% | +6.836% | -6.445% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.42 | 11.2 | 6 | -4.17% |
| high | 1585.45 | 9.3 | 3 | +3.75% |
| high | 1668.57 | 8.8 | 5 | +9.19% |
| high | 1844.37 | 8.0 | 5 | +20.70% |
| high | 1496.09 | 7.9 | 4 | -2.10% |
| low | 1633.79 | 7.8 | 3 | +6.91% |
| low | 1301.96 | 7.0 | 2 | -14.80% |
| low | 1536.36 | 6.8 | 3 | +0.54% |
| high | 1656.67 | 6.6 | 4 | +8.41% |
| high | 1466.87 | 6.5 | 7 | -4.01% |
| low | 1652.14 | 6.5 | 6 | +8.12% |
| high | 1487.24 | 6.4 | 5 | -2.67% |
| low | 1619.80 | 6.3 | 3 | +6.00% |
| low | 1448.52 | 6.2 | 4 | -5.21% |
| high | 1731.14 | 5.3 | 3 | +13.29% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
