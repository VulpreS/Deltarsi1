# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-15T20:00:00+00:00; **9969** closed candles.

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

### All first fades — 1387 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1386 | 50.8% | +0.043% | +1.084% | -1.080% |
| 12h | 1386 | 50.9% | +0.028% | +1.554% | -1.582% |
| 24h | 1385 | 51.7% | +0.038% | +2.267% | -2.302% |
| 48h | 1379 | 51.8% | +0.050% | +3.302% | -3.352% |
| 72h | 1375 | 53.6% | +0.088% | +4.060% | -4.160% |
| 120h | 1364 | 52.1% | -0.062% | +5.343% | -5.397% |
| 168h | 1359 | 51.3% | -0.065% | +6.322% | -6.325% |

### First fades near liquidity — 1125 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1124 | 50.1% | +0.007% | +1.004% | -1.034% |
| 12h | 1124 | 51.0% | -0.005% | +1.463% | -1.534% |
| 24h | 1124 | 52.8% | +0.060% | +2.151% | -2.187% |
| 48h | 1118 | 51.9% | +0.080% | +3.177% | -3.200% |
| 72h | 1114 | 52.9% | -0.014% | +3.898% | -4.065% |
| 120h | 1103 | 51.4% | -0.198% | +5.187% | -5.383% |
| 168h | 1101 | 51.8% | -0.038% | +6.206% | -6.264% |

### First fades with liquidity sweep — 301 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 301 | 51.5% | +0.085% | +1.186% | -1.103% |
| 12h | 301 | 52.8% | +0.001% | +1.623% | -1.621% |
| 24h | 301 | 53.2% | +0.124% | +2.479% | -2.367% |
| 48h | 299 | 51.2% | +0.022% | +3.455% | -3.493% |
| 72h | 298 | 52.3% | -0.283% | +4.048% | -4.406% |
| 120h | 294 | 51.4% | -0.530% | +5.278% | -5.666% |
| 168h | 292 | 50.0% | -0.269% | +6.270% | -6.540% |

### Near or swept — 1142 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1141 | 50.3% | +0.014% | +1.014% | -1.033% |
| 12h | 1141 | 50.7% | -0.015% | +1.468% | -1.540% |
| 24h | 1141 | 52.8% | +0.045% | +2.152% | -2.201% |
| 48h | 1135 | 51.5% | +0.049% | +3.169% | -3.224% |
| 72h | 1131 | 52.6% | -0.041% | +3.890% | -4.102% |
| 120h | 1120 | 51.3% | -0.193% | +5.191% | -5.413% |
| 168h | 1118 | 51.6% | -0.019% | +6.231% | -6.287% |

### Away from liquidity — 245 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 245 | 53.1% | +0.177% | +1.406% | -1.300% |
| 12h | 245 | 51.4% | +0.230% | +1.956% | -1.777% |
| 24h | 244 | 46.7% | +0.004% | +2.806% | -2.773% |
| 48h | 244 | 52.9% | +0.054% | +3.919% | -3.944% |
| 72h | 244 | 58.2% | +0.682% | +4.849% | -4.426% |
| 120h | 244 | 55.3% | +0.539% | +6.040% | -5.326% |
| 168h | 241 | 49.8% | -0.280% | +6.745% | -6.503% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | +4.32% |
| high | 1668.57 | 8.8 | 5 | +18.84% |
| high | 1844.37 | 8.0 | 5 | +31.36% |
| low | 1633.79 | 7.8 | 3 | +16.36% |
| high | 1496.10 | 6.9 | 3 | +6.55% |
| high | 1656.67 | 6.6 | 4 | +17.99% |
| low | 1751.09 | 6.6 | 2 | +24.71% |
| high | 1466.87 | 6.5 | 7 | +4.47% |
| low | 1652.14 | 6.5 | 6 | +17.67% |
| low | 1619.80 | 6.3 | 3 | +15.36% |
| low | 1734.07 | 5.9 | 2 | +23.50% |
| high | 1731.14 | 5.3 | 3 | +23.29% |
| low | 1367.89 | 5.3 | 2 | -2.58% |
| high | 1487.78 | 5.1 | 4 | +5.96% |
| low | 1537.06 | 5.1 | 2 | +9.47% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
