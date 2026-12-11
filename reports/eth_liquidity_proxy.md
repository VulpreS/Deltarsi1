# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-11T17:00:00+00:00; **9870** closed candles.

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

### All first fades — 1370 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1368 | 50.9% | +0.049% | +1.089% | -1.077% |
| 12h | 1367 | 51.1% | +0.045% | +1.562% | -1.571% |
| 24h | 1364 | 51.8% | +0.049% | +2.280% | -2.290% |
| 48h | 1361 | 51.3% | +0.018% | +3.294% | -3.371% |
| 72h | 1358 | 53.2% | +0.067% | +4.049% | -4.180% |
| 120h | 1350 | 51.9% | -0.081% | +5.341% | -5.415% |
| 168h | 1347 | 51.4% | -0.067% | +6.318% | -6.328% |

### First fades near liquidity — 1109 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1107 | 50.2% | +0.014% | +1.010% | -1.031% |
| 12h | 1106 | 51.4% | +0.016% | +1.472% | -1.520% |
| 24h | 1103 | 53.0% | +0.074% | +2.164% | -2.169% |
| 48h | 1102 | 51.4% | +0.047% | +3.170% | -3.217% |
| 72h | 1100 | 52.5% | -0.037% | +3.885% | -4.084% |
| 120h | 1098 | 51.4% | -0.201% | +5.187% | -5.388% |
| 168h | 1097 | 51.9% | -0.033% | +6.210% | -6.262% |

### First fades with liquidity sweep — 297 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 297 | 51.2% | +0.086% | +1.189% | -1.105% |
| 12h | 296 | 53.0% | +0.014% | +1.630% | -1.609% |
| 24h | 294 | 53.4% | +0.125% | +2.498% | -2.355% |
| 48h | 293 | 50.5% | -0.009% | +3.469% | -3.509% |
| 72h | 292 | 51.4% | -0.325% | +4.044% | -4.438% |
| 120h | 291 | 51.5% | -0.526% | +5.289% | -5.670% |
| 168h | 291 | 49.8% | -0.289% | +6.271% | -6.542% |

### Near or swept — 1126 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1124 | 50.4% | +0.021% | +1.020% | -1.029% |
| 12h | 1123 | 51.1% | +0.005% | +1.477% | -1.526% |
| 24h | 1120 | 52.9% | +0.059% | +2.165% | -2.184% |
| 48h | 1119 | 51.0% | +0.016% | +3.162% | -3.242% |
| 72h | 1117 | 52.2% | -0.063% | +3.877% | -4.121% |
| 120h | 1115 | 51.3% | -0.197% | +5.191% | -5.418% |
| 168h | 1114 | 51.7% | -0.013% | +6.235% | -6.285% |

### Away from liquidity — 244 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 244 | 52.9% | +0.176% | +1.409% | -1.297% |
| 12h | 244 | 51.2% | +0.229% | +1.954% | -1.776% |
| 24h | 244 | 46.7% | +0.004% | +2.806% | -2.773% |
| 48h | 242 | 52.5% | +0.028% | +3.906% | -3.970% |
| 72h | 241 | 57.7% | +0.671% | +4.846% | -4.455% |
| 120h | 235 | 54.5% | +0.470% | +6.055% | -5.398% |
| 168h | 233 | 49.8% | -0.326% | +6.714% | -6.537% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| high | 1668.57 | 8.8 | 5 | +15.42% |
| high | 1844.37 | 8.0 | 5 | +27.58% |
| low | 1633.79 | 7.8 | 3 | +13.01% |
| high | 1656.67 | 6.6 | 4 | +14.59% |
| low | 1751.09 | 6.6 | 2 | +21.12% |
| low | 1652.14 | 6.5 | 6 | +14.28% |
| low | 1619.80 | 6.3 | 3 | +12.04% |
| low | 1734.07 | 5.9 | 2 | +19.95% |
| high | 2107.40 | 5.9 | 2 | +45.77% |
| high | 1731.14 | 5.3 | 3 | +19.74% |
| low | 1537.06 | 5.1 | 2 | +6.32% |
| high | 1834.78 | 5.0 | 4 | +26.91% |
| low | 1464.64 | 5.0 | 2 | +1.31% |
| low | 1811.18 | 4.9 | 2 | +25.28% |
| high | 1698.64 | 4.8 | 2 | +17.50% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
