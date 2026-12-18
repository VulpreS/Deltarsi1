# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-18T07:00:00+00:00; **10028** closed candles.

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

### All first fades — 1391 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1391 | 50.9% | +0.044% | +1.089% | -1.082% |
| 12h | 1391 | 51.0% | +0.036% | +1.562% | -1.583% |
| 24h | 1389 | 51.8% | +0.051% | +2.282% | -2.297% |
| 48h | 1388 | 51.6% | +0.025% | +3.303% | -3.376% |
| 72h | 1386 | 53.8% | +0.114% | +4.078% | -4.173% |
| 120h | 1376 | 51.8% | -0.087% | +5.353% | -5.401% |
| 168h | 1367 | 51.3% | -0.050% | +6.325% | -6.328% |

### First fades near liquidity — 1128 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1128 | 50.2% | +0.007% | +1.010% | -1.038% |
| 12h | 1128 | 51.1% | +0.001% | +1.471% | -1.537% |
| 24h | 1126 | 52.9% | +0.064% | +2.160% | -2.184% |
| 48h | 1126 | 51.6% | +0.048% | +3.178% | -3.229% |
| 72h | 1124 | 53.0% | +0.017% | +3.918% | -4.082% |
| 120h | 1115 | 51.1% | -0.227% | +5.201% | -5.387% |
| 168h | 1106 | 51.6% | -0.042% | +6.197% | -6.279% |

### First fades with liquidity sweep — 301 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 301 | 51.5% | +0.085% | +1.186% | -1.103% |
| 12h | 301 | 52.8% | +0.001% | +1.623% | -1.621% |
| 24h | 301 | 53.2% | +0.124% | +2.479% | -2.367% |
| 48h | 301 | 51.2% | +0.021% | +3.465% | -3.496% |
| 72h | 301 | 52.5% | -0.223% | +4.090% | -4.402% |
| 120h | 298 | 51.0% | -0.564% | +5.272% | -5.670% |
| 168h | 296 | 49.7% | -0.278% | +6.239% | -6.581% |

### Near or swept — 1145 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1145 | 50.4% | +0.014% | +1.020% | -1.036% |
| 12h | 1145 | 50.8% | -0.010% | +1.475% | -1.543% |
| 24h | 1143 | 52.8% | +0.049% | +2.161% | -2.198% |
| 48h | 1143 | 51.3% | +0.017% | +3.171% | -3.253% |
| 72h | 1141 | 52.8% | -0.010% | +3.909% | -4.118% |
| 120h | 1132 | 51.1% | -0.222% | +5.205% | -5.417% |
| 168h | 1123 | 51.5% | -0.023% | +6.221% | -6.302% |

### Away from liquidity — 246 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 246 | 53.3% | +0.185% | +1.411% | -1.295% |
| 12h | 246 | 51.6% | +0.248% | +1.969% | -1.771% |
| 24h | 246 | 47.2% | +0.057% | +2.846% | -2.759% |
| 48h | 245 | 53.1% | +0.059% | +3.916% | -3.951% |
| 72h | 245 | 58.4% | +0.693% | +4.868% | -4.430% |
| 120h | 244 | 55.3% | +0.539% | +6.040% | -5.326% |
| 168h | 244 | 50.4% | -0.174% | +6.801% | -6.449% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | +2.31% |
| high | 1668.57 | 8.8 | 5 | +16.54% |
| high | 1844.37 | 8.0 | 5 | +28.82% |
| low | 1633.79 | 7.8 | 3 | +14.11% |
| low | 1301.96 | 7.0 | 2 | -9.06% |
| high | 1496.10 | 6.9 | 3 | +4.50% |
| high | 1656.67 | 6.6 | 4 | +15.71% |
| low | 1751.09 | 6.6 | 2 | +22.31% |
| high | 1466.87 | 6.5 | 7 | +2.46% |
| low | 1652.14 | 6.5 | 6 | +15.40% |
| low | 1619.80 | 6.3 | 3 | +13.14% |
| low | 1734.07 | 5.9 | 2 | +21.12% |
| high | 1731.14 | 5.3 | 3 | +20.91% |
| low | 1367.89 | 5.3 | 2 | -4.46% |
| high | 1487.78 | 5.1 | 4 | +3.92% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
