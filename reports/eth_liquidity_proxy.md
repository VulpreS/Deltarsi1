# ETHUSDT 1H — causal liquidity heatmap proxy + DeltaRSI

Period: 2025-10-26T12:00:00+00:00 to 2026-12-13T15:00:00+00:00; **9916** closed candles.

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

### All first fades — 1377 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1376 | 50.9% | +0.048% | +1.086% | -1.075% |
| 12h | 1376 | 51.1% | +0.044% | +1.558% | -1.569% |
| 24h | 1373 | 51.9% | +0.051% | +2.274% | -2.288% |
| 48h | 1369 | 51.5% | +0.029% | +3.294% | -3.364% |
| 72h | 1364 | 53.4% | +0.072% | +4.054% | -4.173% |
| 120h | 1358 | 51.9% | -0.072% | +5.341% | -5.407% |
| 168h | 1350 | 51.4% | -0.058% | +6.325% | -6.331% |

### First fades near liquidity — 1116 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1115 | 50.2% | +0.013% | +1.006% | -1.029% |
| 12h | 1115 | 51.3% | +0.015% | +1.467% | -1.518% |
| 24h | 1112 | 53.1% | +0.076% | +2.158% | -2.168% |
| 48h | 1108 | 51.5% | +0.056% | +3.166% | -3.214% |
| 72h | 1103 | 52.6% | -0.034% | +3.889% | -4.080% |
| 120h | 1100 | 51.4% | -0.199% | +5.187% | -5.386% |
| 168h | 1098 | 51.8% | -0.037% | +6.205% | -6.265% |

### First fades with liquidity sweep — 298 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 298 | 51.3% | +0.086% | +1.186% | -1.105% |
| 12h | 298 | 53.0% | +0.013% | +1.625% | -1.612% |
| 24h | 298 | 53.0% | +0.119% | +2.476% | -2.362% |
| 48h | 297 | 50.8% | +0.003% | +3.445% | -3.506% |
| 72h | 294 | 51.7% | -0.315% | +4.047% | -4.428% |
| 120h | 292 | 51.4% | -0.528% | +5.283% | -5.671% |
| 168h | 291 | 49.8% | -0.289% | +6.271% | -6.542% |

### Near or swept — 1133 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1132 | 50.4% | +0.021% | +1.016% | -1.028% |
| 12h | 1132 | 51.1% | +0.005% | +1.472% | -1.525% |
| 24h | 1129 | 53.0% | +0.061% | +2.159% | -2.183% |
| 48h | 1125 | 51.2% | +0.024% | +3.158% | -3.239% |
| 72h | 1120 | 52.3% | -0.060% | +3.881% | -4.118% |
| 120h | 1117 | 51.3% | -0.195% | +5.191% | -5.416% |
| 168h | 1115 | 51.7% | -0.017% | +6.230% | -6.287% |

### Away from liquidity — 244 events

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 244 | 52.9% | +0.176% | +1.409% | -1.297% |
| 12h | 244 | 51.2% | +0.229% | +1.954% | -1.776% |
| 24h | 244 | 46.7% | +0.004% | +2.806% | -2.773% |
| 48h | 244 | 52.9% | +0.054% | +3.919% | -3.944% |
| 72h | 244 | 58.2% | +0.682% | +4.849% | -4.426% |
| 120h | 241 | 54.8% | +0.498% | +6.039% | -5.366% |
| 168h | 235 | 50.2% | -0.251% | +6.779% | -6.538% |

## Current strongest heuristic zones

| Side | Price (USDT) | Relative strength | Pivot confirmations | Distance from latest close |
|---|---:|---:|---:|---:|
| high | 1668.57 | 8.8 | 5 | +12.63% |
| low | 1464.95 | 8.8 | 4 | -1.12% |
| high | 1844.37 | 8.0 | 5 | +24.50% |
| low | 1633.79 | 7.8 | 3 | +10.28% |
| high | 1496.10 | 6.9 | 3 | +0.99% |
| high | 1656.67 | 6.6 | 4 | +11.83% |
| low | 1751.09 | 6.6 | 2 | +18.20% |
| high | 1466.87 | 6.5 | 7 | -0.99% |
| low | 1652.14 | 6.5 | 6 | +11.52% |
| low | 1619.80 | 6.3 | 3 | +9.34% |
| low | 1734.07 | 5.9 | 2 | +17.05% |
| high | 1731.14 | 5.3 | 3 | +16.85% |
| low | 1537.06 | 5.1 | 2 | +3.75% |
| high | 1834.78 | 5.0 | 4 | +23.85% |
| low | 1811.18 | 4.9 | 2 | +22.26% |

## Caveats

- Event outcomes overlap; no transaction fees, spread, funding, slippage, position sizing or stop/TP simulation.
- A historical pivot level is only a liquidity *proxy*, not proof of pending stops or forced liquidations.
- MFE/MAE are separate maxima and minima; the ordering is unknown.
- Zone merge width, age, and proximity are exploratory parameters and should be tested out of sample.
- The mirrored-log RSI delta can have discontinuities around RSI 50.
- The initial 7 days are used for warmup. No 2–4 wave-divergence filter is applied in this version.
- Historical zones are reconstructed causally, but the latest-zone snapshot is not a historical heatmap.
