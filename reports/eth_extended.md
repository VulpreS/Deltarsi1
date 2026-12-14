# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-14T16:00:00+00:00; **9941** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1413**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1411 | 50.7% | +0.036% | +1.079% | -1.081% |
| 12h | 1410 | 50.5% | +0.018% | +1.544% | -1.585% |
| 24h | 1407 | 51.2% | +0.003% | +2.253% | -2.322% |
| 48h | 1403 | 51.3% | -0.008% | +3.284% | -3.432% |
| 72h | 1398 | 53.3% | +0.070% | +4.086% | -4.255% |
| 120h | 1390 | 51.7% | -0.088% | +5.402% | -5.488% |
| 168h | 1383 | 51.0% | -0.121% | +6.359% | -6.468% |

## All fading bars
Events: **5548**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5545 | 49.6% | -0.009% | +1.094% | -1.146% |
| 12h | 5540 | 49.0% | -0.045% | +1.556% | -1.687% |
| 24h | 5532 | 50.3% | -0.056% | +2.248% | -2.484% |
| 48h | 5519 | 50.8% | -0.048% | +3.285% | -3.614% |
| 72h | 5506 | 52.9% | +0.020% | +4.109% | -4.369% |
| 120h | 5476 | 50.3% | -0.156% | +5.371% | -5.618% |
| 168h | 5453 | 51.8% | -0.289% | +6.280% | -6.651% |

## Actual Pine color transitions to less intense shades
Events: **1600**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1598 | 49.9% | +0.013% | +1.076% | -1.103% |
| 12h | 1596 | 50.2% | -0.000% | +1.546% | -1.608% |
| 24h | 1593 | 50.5% | -0.026% | +2.245% | -2.368% |
| 48h | 1589 | 50.7% | -0.064% | +3.283% | -3.508% |
| 72h | 1584 | 52.7% | +0.041% | +4.083% | -4.318% |
| 120h | 1575 | 51.0% | -0.118% | +5.400% | -5.528% |
| 168h | 1568 | 51.0% | -0.171% | +6.329% | -6.495% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
