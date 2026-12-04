# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-04T02:00:00+00:00; **9687** closed candles.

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

### All first fades — 1345 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1345 | 50.7% | +0.046% | +1.077% | -1.067% |
| 12h | 1345 | 51.1% | +0.045% | +1.551% | -1.555% |
| 24h | 1343 | 51.7% | +0.020% | +2.238% | -2.274% |
| 48h | 1339 | 51.1% | +0.014% | +3.241% | -3.326% |
| 72h | 1336 | 53.1% | +0.106% | +3.985% | -4.099% |
| 120h | 1327 | 52.0% | -0.055% | +5.260% | -5.287% |
| 168h | 1322 | 51.7% | +0.009% | +6.236% | -6.148% |

### First fades near liquidity — 1097 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1097 | 50.2% | +0.017% | +1.008% | -1.025% |
| 12h | 1097 | 51.4% | +0.016% | +1.470% | -1.515% |
| 24h | 1096 | 53.1% | +0.076% | +2.159% | -2.157% |
| 48h | 1092 | 51.6% | +0.078% | +3.164% | -3.176% |
| 72h | 1089 | 52.5% | +0.017% | +3.863% | -3.997% |
| 120h | 1080 | 51.7% | -0.144% | +5.131% | -5.240% |
| 168h | 1075 | 52.3% | +0.072% | +6.136% | -6.043% |

### First fades with liquidity sweep — 291 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 291 | 50.9% | +0.083% | +1.185% | -1.100% |
| 12h | 291 | 52.9% | +0.004% | +1.619% | -1.612% |
| 24h | 291 | 53.3% | +0.118% | +2.485% | -2.364% |
| 48h | 289 | 51.2% | +0.056% | +3.474% | -3.456% |
| 72h | 288 | 51.4% | -0.215% | +4.036% | -4.301% |
| 120h | 286 | 52.1% | -0.418% | +5.247% | -5.470% |
| 168h | 284 | 50.4% | -0.211% | +6.227% | -6.311% |

### Near or swept — 1114 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1114 | 50.4% | +0.024% | +1.018% | -1.024% |
| 12h | 1114 | 51.2% | +0.005% | +1.474% | -1.522% |
| 24h | 1113 | 53.0% | +0.061% | +2.160% | -2.173% |
| 48h | 1109 | 51.2% | +0.045% | +3.156% | -3.202% |
| 72h | 1106 | 52.3% | -0.010% | +3.855% | -4.036% |
| 120h | 1097 | 51.6% | -0.141% | +5.136% | -5.273% |
| 168h | 1092 | 52.1% | +0.090% | +6.162% | -6.070% |

### Away from liquidity — 231 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 231 | 51.9% | +0.150% | +1.365% | -1.274% |
| 12h | 231 | 50.6% | +0.239% | +1.918% | -1.711% |
| 24h | 230 | 45.2% | -0.176% | +2.617% | -2.763% |
| 48h | 230 | 50.4% | -0.139% | +3.648% | -3.923% |
| 72h | 230 | 57.4% | +0.665% | +4.613% | -4.402% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2407.38 | 23.5 | 11 | +51.35% |
| low | 2235.38 | 12.1 | 8 | +40.54% |
| high | 1668.57 | 8.8 | 5 | +4.90% |
| high | 2445.95 | 8.4 | 5 | +53.77% |
| high | 1844.37 | 8.0 | 5 | +15.95% |
| low | 1633.79 | 7.8 | 3 | +2.71% |
| low | 2307.41 | 6.9 | 3 | +45.06% |
| low | 2226.61 | 6.9 | 5 | +39.98% |
| low | 2209.38 | 6.9 | 4 | +38.90% |
| high | 1656.67 | 6.6 | 4 | +4.15% |
| low | 1751.09 | 6.6 | 2 | +10.09% |
| low | 1652.14 | 6.5 | 6 | +3.87% |
| low | 1619.80 | 6.3 | 3 | +1.83% |
| low | 1734.07 | 5.9 | 2 | +9.02% |
| high | 2107.40 | 5.9 | 2 | +32.49% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
