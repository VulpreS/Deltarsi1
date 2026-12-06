# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-06T09:00:00+00:00; **9742** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1378**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1378 | 50.6% | +0.037% | +1.077% | -1.076% |
| 12h | 1378 | 50.7% | +0.020% | +1.545% | -1.580% |
| 24h | 1377 | 51.1% | -0.015% | +2.245% | -2.321% |
| 48h | 1376 | 50.7% | -0.044% | +3.262% | -3.441% |
| 72h | 1373 | 52.8% | +0.056% | +4.040% | -4.257% |
| 120h | 1366 | 51.5% | -0.098% | +5.353% | -5.426% |
| 168h | 1357 | 51.1% | -0.103% | +6.277% | -6.347% |

## All fading bars
Events: **5432**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5430 | 49.8% | -0.006% | +1.092% | -1.139% |
| 12h | 5424 | 48.9% | -0.053% | +1.549% | -1.684% |
| 24h | 5414 | 50.0% | -0.091% | +2.225% | -2.486% |
| 48h | 5401 | 50.2% | -0.108% | +3.222% | -3.623% |
| 72h | 5383 | 52.5% | +0.010% | +4.040% | -4.339% |
| 120h | 5358 | 50.0% | -0.184% | +5.287% | -5.549% |
| 168h | 5336 | 51.7% | -0.321% | +6.173% | -6.565% |

## Actual Pine color transitions to less intense shades
Events: **1562**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1562 | 49.9% | +0.016% | +1.074% | -1.097% |
| 12h | 1562 | 50.3% | +0.001% | +1.546% | -1.603% |
| 24h | 1561 | 50.4% | -0.043% | +2.239% | -2.366% |
| 48h | 1558 | 50.1% | -0.109% | +3.250% | -3.512% |
| 72h | 1554 | 52.2% | +0.030% | +4.029% | -4.307% |
| 120h | 1546 | 50.9% | -0.137% | +5.334% | -5.463% |
| 168h | 1537 | 51.1% | -0.167% | +6.235% | -6.381% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
