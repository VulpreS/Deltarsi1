# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-11-30T10:00:00+00:00; **9599** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1362**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1361 | 50.5% | +0.036% | +1.067% | -1.070% |
| 12h | 1361 | 50.4% | +0.009% | +1.526% | -1.567% |
| 24h | 1357 | 51.1% | -0.021% | +2.212% | -2.299% |
| 48h | 1354 | 50.7% | -0.041% | +3.227% | -3.408% |
| 72h | 1352 | 52.9% | +0.097% | +4.024% | -4.185% |
| 120h | 1345 | 51.7% | -0.074% | +5.324% | -5.383% |
| 168h | 1340 | 51.0% | -0.083% | +6.274% | -6.313% |

## All fading bars
Events: **5348**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5345 | 49.5% | -0.009% | +1.074% | -1.124% |
| 12h | 5343 | 48.9% | -0.064% | +1.518% | -1.663% |
| 24h | 5336 | 50.1% | -0.089% | +2.192% | -2.449% |
| 48h | 5320 | 50.4% | -0.069% | +3.196% | -3.565% |
| 72h | 5308 | 52.5% | +0.031% | +4.026% | -4.292% |
| 120h | 5280 | 50.1% | -0.180% | +5.258% | -5.526% |
| 168h | 5251 | 51.6% | -0.277% | +6.172% | -6.521% |

## Actual Pine color transitions to less intense shades
Events: **1542**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1541 | 49.7% | +0.016% | +1.061% | -1.086% |
| 12h | 1541 | 50.1% | -0.011% | +1.519% | -1.586% |
| 24h | 1537 | 50.4% | -0.054% | +2.198% | -2.342% |
| 48h | 1534 | 50.1% | -0.099% | +3.211% | -3.474% |
| 72h | 1531 | 52.3% | +0.062% | +4.011% | -4.246% |
| 120h | 1523 | 51.0% | -0.118% | +5.308% | -5.428% |
| 168h | 1517 | 50.9% | -0.147% | +6.237% | -6.351% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
