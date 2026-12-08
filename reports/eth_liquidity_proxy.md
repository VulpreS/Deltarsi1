# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-08T12:00:00+00:00; **9793** closed candles.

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

### All first fades — 1357 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1356 | 50.9% | +0.050% | +1.088% | -1.071% |
| 12h | 1355 | 51.1% | +0.044% | +1.560% | -1.567% |
| 24h | 1354 | 51.7% | +0.040% | +2.272% | -2.291% |
| 48h | 1350 | 51.0% | +0.007% | +3.277% | -3.374% |
| 72h | 1348 | 53.1% | +0.066% | +4.035% | -4.179% |
| 120h | 1344 | 51.8% | -0.101% | +5.307% | -5.405% |
| 168h | 1337 | 51.5% | -0.052% | +6.286% | -6.262% |

### First fades near liquidity — 1100 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1099 | 50.2% | +0.015% | +1.008% | -1.027% |
| 12h | 1099 | 51.4% | +0.015% | +1.469% | -1.517% |
| 24h | 1098 | 53.0% | +0.068% | +2.156% | -2.170% |
| 48h | 1098 | 51.4% | +0.049% | +3.159% | -3.218% |
| 72h | 1097 | 52.4% | -0.035% | +3.886% | -4.080% |
| 120h | 1097 | 51.4% | -0.198% | +5.191% | -5.384% |
| 168h | 1090 | 52.0% | -0.003% | +6.198% | -6.184% |

### First fades with liquidity sweep — 292 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 292 | 51.0% | +0.085% | +1.188% | -1.098% |
| 12h | 292 | 53.1% | +0.004% | +1.620% | -1.609% |
| 24h | 291 | 53.3% | +0.118% | +2.485% | -2.364% |
| 48h | 291 | 50.9% | +0.006% | +3.456% | -3.510% |
| 72h | 291 | 51.2% | -0.326% | +4.046% | -4.432% |
| 120h | 291 | 51.5% | -0.526% | +5.289% | -5.670% |
| 168h | 288 | 50.0% | -0.285% | +6.236% | -6.433% |

### Near or swept — 1117 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1116 | 50.4% | +0.022% | +1.018% | -1.026% |
| 12h | 1116 | 51.2% | +0.004% | +1.474% | -1.523% |
| 24h | 1115 | 52.9% | +0.052% | +2.157% | -2.185% |
| 48h | 1115 | 51.0% | +0.017% | +3.151% | -3.243% |
| 72h | 1114 | 52.2% | -0.062% | +3.877% | -4.117% |
| 120h | 1114 | 51.3% | -0.194% | +5.195% | -5.415% |
| 168h | 1107 | 51.9% | +0.016% | +6.223% | -6.208% |

### Away from liquidity — 240 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 240 | 52.9% | +0.179% | +1.412% | -1.281% |
| 12h | 239 | 51.0% | +0.231% | +1.959% | -1.771% |
| 24h | 239 | 46.0% | -0.015% | +2.807% | -2.785% |
| 48h | 235 | 51.1% | -0.039% | +3.873% | -3.995% |
| 72h | 234 | 57.7% | +0.676% | +4.784% | -4.470% |
| 120h | 230 | 53.9% | +0.353% | +5.848% | -5.357% |
| 168h | 230 | 49.6% | -0.379% | +6.588% | -6.522% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 2235.38 | 12.1 | 8 | +54.13% |
| high | 1668.57 | 8.8 | 5 | +15.05% |
| high | 1844.37 | 8.0 | 5 | +27.17% |
| low | 1633.79 | 7.8 | 3 | +12.65% |
| high | 1656.67 | 6.6 | 4 | +14.23% |
| low | 1751.09 | 6.6 | 2 | +20.74% |
| low | 1652.14 | 6.5 | 6 | +13.91% |
| low | 1619.80 | 6.3 | 3 | +11.68% |
| low | 1734.07 | 5.9 | 2 | +19.56% |
| high | 2107.40 | 5.9 | 2 | +45.30% |
| high | 1731.14 | 5.3 | 3 | +19.36% |
| low | 1537.06 | 5.1 | 2 | +5.98% |
| high | 1834.78 | 5.0 | 4 | +26.51% |
| low | 1811.18 | 4.9 | 2 | +24.88% |
| high | 1698.64 | 4.8 | 2 | +17.12% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
