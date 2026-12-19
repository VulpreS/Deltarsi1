# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-19T07:00:00+00:00; **10052** closed candles.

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

### All first fades — 1393 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1392 | 50.9% | +0.046% | +1.090% | -1.081% |
| 12h | 1392 | 51.0% | +0.040% | +1.567% | -1.582% |
| 24h | 1391 | 51.8% | +0.048% | +2.282% | -2.301% |
| 48h | 1389 | 51.6% | +0.033% | +3.309% | -3.374% |
| 72h | 1388 | 53.7% | +0.102% | +4.083% | -4.181% |
| 120h | 1381 | 51.8% | -0.087% | +5.372% | -5.399% |
| 168h | 1372 | 51.3% | -0.047% | +6.324% | -6.339% |

### First fades near liquidity — 1130 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1129 | 50.2% | +0.009% | +1.012% | -1.037% |
| 12h | 1129 | 51.1% | +0.006% | +1.476% | -1.536% |
| 24h | 1128 | 52.8% | +0.061% | +2.160% | -2.188% |
| 48h | 1126 | 51.6% | +0.048% | +3.178% | -3.229% |
| 72h | 1126 | 52.9% | +0.002% | +3.924% | -4.092% |
| 120h | 1120 | 51.1% | -0.226% | +5.225% | -5.385% |
| 168h | 1111 | 51.7% | -0.039% | +6.196% | -6.294% |

### First fades with liquidity sweep — 301 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 301 | 51.5% | +0.085% | +1.186% | -1.103% |
| 12h | 301 | 52.8% | +0.001% | +1.623% | -1.621% |
| 24h | 301 | 53.2% | +0.124% | +2.479% | -2.367% |
| 48h | 301 | 51.2% | +0.021% | +3.465% | -3.496% |
| 72h | 301 | 52.5% | -0.223% | +4.090% | -4.402% |
| 120h | 300 | 50.7% | -0.577% | +5.315% | -5.655% |
| 168h | 297 | 49.5% | -0.283% | +6.231% | -6.594% |

### Near or swept — 1147 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1146 | 50.4% | +0.016% | +1.022% | -1.035% |
| 12h | 1146 | 50.9% | -0.004% | +1.481% | -1.542% |
| 24h | 1145 | 52.8% | +0.047% | +2.161% | -2.202% |
| 48h | 1143 | 51.3% | +0.017% | +3.171% | -3.253% |
| 72h | 1143 | 52.7% | -0.025% | +3.915% | -4.128% |
| 120h | 1137 | 51.0% | -0.221% | +5.228% | -5.414% |
| 168h | 1128 | 51.5% | -0.020% | +6.221% | -6.316% |

### Away from liquidity — 246 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 246 | 53.3% | +0.185% | +1.411% | -1.295% |
| 12h | 246 | 51.6% | +0.248% | +1.969% | -1.771% |
| 24h | 246 | 47.2% | +0.057% | +2.846% | -2.759% |
| 48h | 246 | 53.3% | +0.107% | +3.951% | -3.935% |
| 72h | 245 | 58.4% | +0.693% | +4.868% | -4.430% |
| 120h | 244 | 55.3% | +0.539% | +6.040% | -5.326% |
| 168h | 244 | 50.4% | -0.174% | +6.801% | -6.449% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| low | 1464.73 | 9.8 | 5 | -7.05% |
| high | 1668.57 | 8.8 | 5 | +5.88% |
| high | 1844.37 | 8.0 | 5 | +17.04% |
| low | 1633.79 | 7.8 | 3 | +3.67% |
| low | 1301.96 | 7.0 | 2 | -17.38% |
| high | 1496.10 | 6.9 | 3 | -5.06% |
| high | 1656.67 | 6.6 | 4 | +5.13% |
| low | 1751.09 | 6.6 | 2 | +11.12% |
| high | 1466.87 | 6.5 | 7 | -6.92% |
| low | 1652.14 | 6.5 | 6 | +4.84% |
| low | 1619.80 | 6.3 | 3 | +2.79% |
| low | 1734.07 | 5.9 | 2 | +10.04% |
| high | 1731.14 | 5.3 | 3 | +9.85% |
| low | 1367.89 | 5.3 | 2 | -13.20% |
| high | 1487.78 | 5.1 | 4 | -5.59% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
