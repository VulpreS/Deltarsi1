# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-20T07:00:00+00:00; **10076** closed candles.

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

### All first fades — 1394 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1393 | 51.0% | +0.046% | +1.091% | -1.081% |
| 12h | 1393 | 51.0% | +0.042% | +1.568% | -1.582% |
| 24h | 1393 | 51.8% | +0.054% | +2.287% | -2.298% |
| 48h | 1391 | 51.5% | +0.022% | +3.308% | -3.383% |
| 72h | 1389 | 53.7% | +0.113% | +4.093% | -4.178% |
| 120h | 1386 | 51.9% | -0.057% | +5.390% | -5.413% |
| 168h | 1376 | 51.2% | -0.065% | +6.337% | -6.346% |

### First fades near liquidity — 1131 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1130 | 50.3% | +0.010% | +1.012% | -1.037% |
| 12h | 1130 | 51.2% | +0.008% | +1.477% | -1.535% |
| 24h | 1130 | 52.9% | +0.068% | +2.167% | -2.185% |
| 48h | 1128 | 51.5% | +0.034% | +3.177% | -3.241% |
| 72h | 1126 | 52.9% | +0.002% | +3.924% | -4.092% |
| 120h | 1124 | 51.2% | -0.199% | +5.239% | -5.402% |
| 168h | 1115 | 51.5% | -0.061% | +6.213% | -6.302% |

### First fades with liquidity sweep — 301 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 301 | 51.5% | +0.085% | +1.186% | -1.103% |
| 12h | 301 | 52.8% | +0.001% | +1.623% | -1.621% |
| 24h | 301 | 53.2% | +0.124% | +2.479% | -2.367% |
| 48h | 301 | 51.2% | +0.021% | +3.465% | -3.496% |
| 72h | 301 | 52.5% | -0.223% | +4.090% | -4.402% |
| 120h | 301 | 50.8% | -0.550% | +5.329% | -5.670% |
| 168h | 298 | 49.3% | -0.305% | +6.247% | -6.601% |

### Near or swept — 1148 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1147 | 50.5% | +0.017% | +1.022% | -1.035% |
| 12h | 1147 | 50.9% | -0.002% | +1.482% | -1.541% |
| 24h | 1147 | 52.8% | +0.054% | +2.168% | -2.199% |
| 48h | 1145 | 51.2% | +0.003% | +3.170% | -3.265% |
| 72h | 1143 | 52.7% | -0.025% | +3.915% | -4.128% |
| 120h | 1141 | 51.2% | -0.195% | +5.243% | -5.431% |
| 168h | 1132 | 51.3% | -0.041% | +6.237% | -6.324% |

### Away from liquidity — 246 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 246 | 53.3% | +0.185% | +1.411% | -1.295% |
| 12h | 246 | 51.6% | +0.248% | +1.969% | -1.771% |
| 24h | 246 | 47.2% | +0.057% | +2.846% | -2.759% |
| 48h | 246 | 53.3% | +0.107% | +3.951% | -3.935% |
| 72h | 246 | 58.5% | +0.751% | +4.923% | -4.412% |
| 120h | 245 | 55.5% | +0.586% | +6.078% | -5.326% |
| 168h | 244 | 50.4% | -0.174% | +6.801% | -6.449% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | -5.56% |
| high | 1668.57 | 8.8 | 5 | +7.58% |
| high | 1844.37 | 8.0 | 5 | +18.92% |
| low | 1633.79 | 7.8 | 3 | +5.34% |
| low | 1301.96 | 7.0 | 2 | -16.06% |
| high | 1496.10 | 6.9 | 3 | -3.54% |
| low | 1536.36 | 6.8 | 3 | -0.94% |
| high | 1656.67 | 6.6 | 4 | +6.81% |
| high | 1466.87 | 6.5 | 7 | -5.42% |
| low | 1652.14 | 6.5 | 6 | +6.52% |
| low | 1619.80 | 6.3 | 3 | +4.44% |
| high | 1731.14 | 5.3 | 3 | +11.62% |
| low | 1367.89 | 5.3 | 2 | -11.80% |
| high | 1487.78 | 5.1 | 4 | -4.07% |
| high | 1698.64 | 4.8 | 2 | +9.52% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
