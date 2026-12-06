# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-06T09:00:00+00:00; **9742** closed candles.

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

### All first fades — 1349 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1349 | 50.8% | +0.049% | +1.083% | -1.069% |
| 12h | 1349 | 51.1% | +0.046% | +1.556% | -1.562% |
| 24h | 1348 | 51.7% | +0.034% | +2.263% | -2.285% |
| 48h | 1347 | 51.0% | -0.003% | +3.267% | -3.366% |
| 72h | 1344 | 53.1% | +0.063% | +4.003% | -4.166% |
| 120h | 1337 | 51.9% | -0.076% | +5.292% | -5.337% |
| 168h | 1328 | 51.5% | -0.039% | +6.235% | -6.201% |

### First fades near liquidity — 1097 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1097 | 50.2% | +0.017% | +1.008% | -1.025% |
| 12h | 1097 | 51.4% | +0.016% | +1.470% | -1.515% |
| 24h | 1097 | 53.1% | +0.072% | +2.157% | -2.165% |
| 48h | 1097 | 51.4% | +0.051% | +3.161% | -3.214% |
| 72h | 1097 | 52.4% | -0.035% | +3.886% | -4.080% |
| 120h | 1090 | 51.6% | -0.168% | +5.172% | -5.301% |
| 168h | 1081 | 52.1% | +0.013% | +6.135% | -6.109% |

### First fades with liquidity sweep — 291 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 291 | 50.9% | +0.083% | +1.185% | -1.100% |
| 12h | 291 | 52.9% | +0.004% | +1.619% | -1.612% |
| 24h | 291 | 53.3% | +0.118% | +2.485% | -2.364% |
| 48h | 291 | 50.9% | +0.006% | +3.456% | -3.510% |
| 72h | 291 | 51.2% | -0.326% | +4.046% | -4.432% |
| 120h | 288 | 51.7% | -0.499% | +5.244% | -5.552% |
| 168h | 286 | 50.3% | -0.197% | +6.245% | -6.307% |

### Near or swept — 1114 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1114 | 50.4% | +0.024% | +1.018% | -1.024% |
| 12h | 1114 | 51.2% | +0.005% | +1.474% | -1.522% |
| 24h | 1114 | 53.0% | +0.057% | +2.158% | -2.181% |
| 48h | 1114 | 51.1% | +0.020% | +3.153% | -3.239% |
| 72h | 1114 | 52.2% | -0.062% | +3.877% | -4.117% |
| 120h | 1107 | 51.5% | -0.165% | +5.177% | -5.333% |
| 168h | 1098 | 51.9% | +0.032% | +6.162% | -6.134% |

### Away from liquidity — 235 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 235 | 52.3% | +0.164% | +1.391% | -1.282% |
| 12h | 235 | 51.1% | +0.242% | +1.944% | -1.754% |
| 24h | 234 | 45.7% | -0.077% | +2.763% | -2.779% |
| 48h | 233 | 50.6% | -0.112% | +3.812% | -3.972% |
| 72h | 230 | 57.4% | +0.665% | +4.613% | -4.402% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2235.38 | 12.1 | 8 | +58.74% |
| high | 1668.57 | 8.8 | 5 | +18.49% |
| high | 1844.37 | 8.0 | 5 | +30.97% |
| low | 1633.79 | 7.8 | 3 | +16.02% |
| low | 2226.61 | 6.9 | 5 | +58.12% |
| low | 2209.38 | 6.9 | 4 | +56.89% |
| high | 1656.67 | 6.6 | 4 | +17.64% |
| low | 1751.09 | 6.6 | 2 | +24.35% |
| low | 1652.14 | 6.5 | 6 | +17.32% |
| low | 1619.80 | 6.3 | 3 | +15.03% |
| low | 1734.07 | 5.9 | 2 | +23.14% |
| high | 2107.40 | 5.9 | 2 | +49.65% |
| high | 1731.14 | 5.3 | 3 | +22.93% |
| low | 1537.06 | 5.1 | 2 | +9.15% |
| high | 1834.78 | 5.0 | 4 | +30.29% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
