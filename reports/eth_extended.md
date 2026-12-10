# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-10T15:00:00+00:00; **9844** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1393**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1392 | 50.6% | +0.038% | +1.084% | -1.082% |
| 12h | 1392 | 50.6% | +0.020% | +1.552% | -1.586% |
| 24h | 1390 | 51.2% | -0.001% | +2.261% | -2.328% |
| 48h | 1387 | 51.0% | -0.025% | +3.283% | -3.448% |
| 72h | 1383 | 52.9% | +0.060% | +4.078% | -4.272% |
| 120h | 1378 | 51.5% | -0.100% | +5.404% | -5.498% |
| 168h | 1374 | 50.9% | -0.142% | +6.336% | -6.477% |

## All fading bars
Events: **5492**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5489 | 49.8% | -0.004% | +1.098% | -1.144% |
| 12h | 5484 | 49.1% | -0.043% | +1.562% | -1.688% |
| 24h | 5476 | 50.3% | -0.060% | +2.255% | -2.490% |
| 48h | 5464 | 50.5% | -0.062% | +3.280% | -3.631% |
| 72h | 5452 | 52.6% | +0.013% | +4.101% | -4.387% |
| 120h | 5418 | 50.1% | -0.186% | +5.352% | -5.638% |
| 168h | 5386 | 51.6% | -0.322% | +6.239% | -6.639% |

## Actual Pine color transitions to less intense shades
Events: **1579**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1578 | 49.9% | +0.016% | +1.081% | -1.103% |
| 12h | 1578 | 50.3% | +0.002% | +1.553% | -1.609% |
| 24h | 1575 | 50.5% | -0.032% | +2.252% | -2.374% |
| 48h | 1572 | 50.3% | -0.082% | +3.280% | -3.524% |
| 72h | 1568 | 52.2% | +0.030% | +4.075% | -4.336% |
| 120h | 1562 | 51.0% | -0.128% | +5.404% | -5.535% |
| 168h | 1555 | 50.9% | -0.190% | +6.301% | -6.492% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
