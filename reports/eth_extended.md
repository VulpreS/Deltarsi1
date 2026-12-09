# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-09T13:00:00+00:00; **9818** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1390**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1389 | 50.6% | +0.038% | +1.083% | -1.080% |
| 12h | 1388 | 50.5% | +0.016% | +1.548% | -1.586% |
| 24h | 1387 | 51.1% | -0.007% | +2.254% | -2.327% |
| 48h | 1383 | 50.9% | -0.027% | +3.275% | -3.448% |
| 72h | 1379 | 52.9% | +0.064% | +4.077% | -4.270% |
| 120h | 1376 | 51.5% | -0.114% | +5.391% | -5.497% |
| 168h | 1369 | 51.1% | -0.124% | +6.334% | -6.430% |

## All fading bars
Events: **5475**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5471 | 49.7% | -0.009% | +1.093% | -1.145% |
| 12h | 5470 | 49.0% | -0.049% | +1.556% | -1.689% |
| 24h | 5464 | 50.1% | -0.068% | +2.245% | -2.491% |
| 48h | 5450 | 50.5% | -0.062% | +3.274% | -3.630% |
| 72h | 5436 | 52.7% | +0.020% | +4.102% | -4.382% |
| 120h | 5405 | 50.0% | -0.202% | +5.335% | -5.630% |
| 168h | 5377 | 51.7% | -0.311% | +6.241% | -6.615% |

## Actual Pine color transitions to less intense shades
Events: **1575**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1574 | 49.9% | +0.015% | +1.079% | -1.101% |
| 12h | 1573 | 50.2% | -0.004% | +1.548% | -1.609% |
| 24h | 1572 | 50.4% | -0.038% | +2.246% | -2.374% |
| 48h | 1568 | 50.3% | -0.084% | +3.273% | -3.524% |
| 72h | 1564 | 52.2% | +0.034% | +4.074% | -4.334% |
| 120h | 1559 | 50.9% | -0.142% | +5.390% | -5.530% |
| 168h | 1550 | 51.0% | -0.174% | +6.299% | -6.450% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
