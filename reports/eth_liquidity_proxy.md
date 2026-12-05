# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-05T09:00:00+00:00; **9718** closed candles.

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

### All first fades — 1348 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1348 | 50.7% | +0.048% | +1.080% | -1.067% |
| 12h | 1347 | 51.2% | +0.047% | +1.553% | -1.555% |
| 24h | 1347 | 51.7% | +0.035% | +2.263% | -2.278% |
| 48h | 1344 | 51.0% | -0.008% | +3.238% | -3.356% |
| 72h | 1339 | 53.2% | +0.105% | +3.998% | -4.107% |
| 120h | 1333 | 52.0% | -0.045% | +5.279% | -5.295% |
| 168h | 1325 | 51.6% | +0.000% | +6.239% | -6.159% |

### First fades near liquidity — 1097 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1097 | 50.2% | +0.017% | +1.008% | -1.025% |
| 12h | 1097 | 51.4% | +0.016% | +1.470% | -1.515% |
| 24h | 1097 | 53.1% | +0.072% | +2.157% | -2.165% |
| 48h | 1097 | 51.4% | +0.051% | +3.161% | -3.214% |
| 72h | 1092 | 52.6% | +0.016% | +3.879% | -4.007% |
| 120h | 1086 | 51.7% | -0.131% | +5.156% | -5.250% |
| 168h | 1078 | 52.2% | +0.061% | +6.139% | -6.057% |

### First fades with liquidity sweep — 291 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 291 | 50.9% | +0.083% | +1.185% | -1.100% |
| 12h | 291 | 52.9% | +0.004% | +1.619% | -1.612% |
| 24h | 291 | 53.3% | +0.118% | +2.485% | -2.364% |
| 48h | 291 | 50.9% | +0.006% | +3.456% | -3.510% |
| 72h | 289 | 51.6% | -0.185% | +4.069% | -4.286% |
| 120h | 287 | 51.9% | -0.432% | +5.243% | -5.487% |
| 168h | 286 | 50.3% | -0.197% | +6.245% | -6.307% |

### Near or swept — 1114 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1114 | 50.4% | +0.024% | +1.018% | -1.024% |
| 12h | 1114 | 51.2% | +0.005% | +1.474% | -1.522% |
| 24h | 1114 | 53.0% | +0.057% | +2.158% | -2.181% |
| 48h | 1114 | 51.1% | +0.020% | +3.153% | -3.239% |
| 72h | 1109 | 52.3% | -0.011% | +3.870% | -4.046% |
| 120h | 1103 | 51.6% | -0.128% | +5.161% | -5.282% |
| 168h | 1095 | 52.1% | +0.080% | +6.166% | -6.083% |

### Away from liquidity — 234 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 234 | 52.1% | +0.162% | +1.375% | -1.275% |
| 12h | 233 | 51.1% | +0.249% | +1.927% | -1.712% |
| 24h | 233 | 45.9% | -0.072% | +2.764% | -2.746% |
| 48h | 230 | 50.4% | -0.139% | +3.648% | -3.923% |
| 72h | 230 | 57.4% | +0.665% | +4.613% | -4.402% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2235.38 | 12.1 | 8 | +60.71% |
| high | 1668.57 | 8.8 | 5 | +19.96% |
| high | 1844.37 | 8.0 | 5 | +32.60% |
| low | 1633.79 | 7.8 | 3 | +17.46% |
| low | 2226.61 | 6.9 | 5 | +60.08% |
| low | 2209.38 | 6.9 | 4 | +58.84% |
| high | 1656.67 | 6.6 | 4 | +19.10% |
| low | 1751.09 | 6.6 | 2 | +25.89% |
| low | 1652.14 | 6.5 | 6 | +18.78% |
| low | 1619.80 | 6.3 | 3 | +16.45% |
| low | 1734.07 | 5.9 | 2 | +24.67% |
| high | 2107.40 | 5.9 | 2 | +51.51% |
| high | 1731.14 | 5.3 | 3 | +24.46% |
| low | 1537.06 | 5.1 | 2 | +10.50% |
| high | 1834.78 | 5.0 | 4 | +31.91% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
