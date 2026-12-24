# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-24T07:00:00+00:00; **10172** closed candles.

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

### All first fades — 1407 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1407 | 51.0% | +0.039% | +1.089% | -1.090% |
| 12h | 1406 | 50.9% | +0.033% | +1.568% | -1.593% |
| 24h | 1406 | 51.6% | +0.041% | +2.287% | -2.312% |
| 48h | 1402 | 51.7% | +0.023% | +3.316% | -3.389% |
| 72h | 1399 | 53.5% | +0.103% | +4.093% | -4.189% |
| 120h | 1393 | 52.0% | -0.062% | +5.403% | -5.420% |
| 168h | 1389 | 51.2% | -0.068% | +6.378% | -6.370% |

### First fades near liquidity — 1142 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1142 | 50.2% | -0.001% | +1.010% | -1.047% |
| 12h | 1142 | 50.9% | -0.005% | +1.477% | -1.550% |
| 24h | 1142 | 52.5% | +0.050% | +2.166% | -2.203% |
| 48h | 1139 | 51.7% | +0.035% | +3.188% | -3.249% |
| 72h | 1136 | 52.7% | -0.010% | +3.925% | -4.106% |
| 120h | 1130 | 51.2% | -0.214% | +5.244% | -5.416% |
| 168h | 1126 | 51.4% | -0.083% | +6.246% | -6.338% |

### First fades with liquidity sweep — 304 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 304 | 51.0% | +0.056% | +1.181% | -1.130% |
| 12h | 304 | 52.6% | -0.009% | +1.622% | -1.645% |
| 24h | 304 | 53.0% | +0.113% | +2.484% | -2.390% |
| 48h | 302 | 51.3% | +0.023% | +3.457% | -3.504% |
| 72h | 302 | 52.3% | -0.226% | +4.087% | -4.407% |
| 120h | 301 | 50.8% | -0.550% | +5.329% | -5.670% |
| 168h | 301 | 49.2% | -0.324% | +6.293% | -6.619% |

### Near or swept — 1159 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1159 | 50.4% | +0.006% | +1.019% | -1.046% |
| 12h | 1159 | 50.6% | -0.015% | +1.481% | -1.555% |
| 24h | 1159 | 52.5% | +0.035% | +2.167% | -2.217% |
| 48h | 1156 | 51.4% | +0.005% | +3.180% | -3.272% |
| 72h | 1153 | 52.5% | -0.036% | +3.915% | -4.142% |
| 120h | 1147 | 51.2% | -0.210% | +5.247% | -5.445% |
| 168h | 1143 | 51.3% | -0.063% | +6.269% | -6.359% |

### Away from liquidity — 248 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 248 | 53.6% | +0.195% | +1.416% | -1.297% |
| 12h | 247 | 51.8% | +0.255% | +1.973% | -1.772% |
| 24h | 247 | 47.4% | +0.065% | +2.852% | -2.757% |
| 48h | 246 | 53.3% | +0.107% | +3.951% | -3.935% |
| 72h | 246 | 58.5% | +0.751% | +4.923% | -4.412% |
| 120h | 246 | 55.7% | +0.624% | +6.128% | -5.305% |
| 168h | 246 | 50.8% | -0.088% | +6.883% | -6.419% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.42 | 11.2 | 6 | -5.77% |
| high | 1585.45 | 9.3 | 3 | +2.02% |
| high | 1668.57 | 8.8 | 5 | +7.37% |
| high | 1496.09 | 7.9 | 4 | -3.73% |
| low | 1633.79 | 7.8 | 3 | +5.13% |
| low | 1301.96 | 7.0 | 2 | -16.22% |
| low | 1536.36 | 6.8 | 3 | -1.14% |
| high | 1656.67 | 6.6 | 4 | +6.60% |
| high | 1466.87 | 6.5 | 7 | -5.61% |
| low | 1652.14 | 6.5 | 6 | +6.31% |
| high | 1487.24 | 6.4 | 5 | -4.30% |
| low | 1619.80 | 6.3 | 3 | +4.23% |
| low | 1448.52 | 6.2 | 4 | -6.79% |
| high | 1541.00 | 5.5 | 2 | -0.84% |
| high | 1731.14 | 5.3 | 3 | +11.39% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
