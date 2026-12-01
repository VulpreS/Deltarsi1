# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-01T18:00:00+00:00; **9631** closed candles.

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

### All first fades — 1338 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1337 | 50.8% | +0.051% | +1.075% | -1.062% |
| 12h | 1337 | 51.1% | +0.043% | +1.542% | -1.547% |
| 24h | 1334 | 51.7% | +0.032% | +2.233% | -2.259% |
| 48h | 1331 | 51.2% | +0.010% | +3.233% | -3.327% |
| 72h | 1325 | 53.1% | +0.105% | +3.984% | -4.091% |
| 120h | 1321 | 52.1% | -0.050% | +5.263% | -5.284% |
| 168h | 1314 | 51.4% | -0.012% | +6.229% | -6.159% |

### First fades near liquidity — 1091 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1090 | 50.4% | +0.025% | +1.007% | -1.018% |
| 12h | 1090 | 51.5% | +0.016% | +1.464% | -1.504% |
| 24h | 1087 | 53.2% | +0.091% | +2.152% | -2.139% |
| 48h | 1084 | 51.7% | +0.074% | +3.154% | -3.177% |
| 72h | 1078 | 52.5% | +0.015% | +3.860% | -3.986% |
| 120h | 1074 | 51.8% | -0.138% | +5.134% | -5.236% |
| 168h | 1067 | 52.0% | +0.047% | +6.126% | -6.055% |

### First fades with liquidity sweep — 289 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 288 | 51.0% | +0.084% | +1.186% | -1.100% |
| 12h | 288 | 53.1% | +0.014% | +1.619% | -1.601% |
| 24h | 288 | 53.5% | +0.141% | +2.494% | -2.310% |
| 48h | 287 | 50.9% | +0.020% | +3.433% | -3.476% |
| 72h | 286 | 51.4% | -0.217% | +4.030% | -4.291% |
| 120h | 284 | 51.8% | -0.434% | +5.246% | -5.494% |
| 168h | 284 | 50.4% | -0.211% | +6.227% | -6.311% |

### Near or swept — 1108 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1107 | 50.6% | +0.032% | +1.018% | -1.016% |
| 12h | 1107 | 51.2% | +0.005% | +1.469% | -1.511% |
| 24h | 1104 | 53.1% | +0.075% | +2.153% | -2.154% |
| 48h | 1101 | 51.3% | +0.041% | +3.146% | -3.202% |
| 72h | 1095 | 52.2% | -0.013% | +3.851% | -4.025% |
| 120h | 1091 | 51.7% | -0.135% | +5.139% | -5.269% |
| 168h | 1084 | 51.8% | +0.065% | +6.153% | -6.082% |

### Away from liquidity — 230 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 230 | 51.7% | +0.145% | +1.350% | -1.279% |
| 12h | 230 | 50.4% | +0.225% | +1.893% | -1.719% |
| 24h | 230 | 45.2% | -0.176% | +2.617% | -2.763% |
| 48h | 230 | 50.4% | -0.139% | +3.648% | -3.923% |
| 72h | 230 | 57.4% | +0.665% | +4.613% | -4.402% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2407.38 | 23.5 | 11 | +42.45% |
| low | 2235.38 | 12.1 | 8 | +32.28% |
| high | 2445.95 | 8.4 | 5 | +44.74% |
| high | 1844.37 | 8.0 | 5 | +9.14% |
| low | 2280.48 | 8.0 | 2 | +34.95% |
| low | 1633.79 | 7.8 | 3 | -3.32% |
| low | 2307.41 | 6.9 | 3 | +36.54% |
| low | 2251.24 | 6.9 | 4 | +33.21% |
| low | 2226.61 | 6.9 | 5 | +31.76% |
| low | 2209.38 | 6.9 | 4 | +30.74% |
| high | 2306.04 | 6.7 | 4 | +36.46% |
| high | 1656.67 | 6.6 | 4 | -1.97% |
| low | 1751.09 | 6.6 | 2 | +3.62% |
| high | 1669.26 | 6.5 | 3 | -1.22% |
| high | 2259.45 | 6.3 | 7 | +33.70% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
