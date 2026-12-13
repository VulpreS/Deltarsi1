# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-13T15:00:00+00:00; **9916** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1406**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1405 | 50.7% | +0.037% | +1.080% | -1.082% |
| 12h | 1405 | 50.6% | +0.019% | +1.547% | -1.586% |
| 24h | 1402 | 51.3% | +0.002% | +2.256% | -2.324% |
| 48h | 1398 | 51.2% | -0.011% | +3.288% | -3.439% |
| 72h | 1393 | 53.1% | +0.066% | +4.089% | -4.262% |
| 120h | 1387 | 51.6% | -0.094% | +5.401% | -5.494% |
| 168h | 1379 | 51.1% | -0.120% | +6.364% | -6.472% |

## All fading bars
Events: **5531**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5528 | 49.7% | -0.007% | +1.095% | -1.146% |
| 12h | 5528 | 49.0% | -0.045% | +1.557% | -1.688% |
| 24h | 5518 | 50.3% | -0.056% | +2.252% | -2.486% |
| 48h | 5506 | 50.7% | -0.050% | +3.288% | -3.619% |
| 72h | 5492 | 52.8% | +0.018% | +4.112% | -4.372% |
| 120h | 5464 | 50.2% | -0.162% | +5.368% | -5.625% |
| 168h | 5438 | 51.8% | -0.289% | +6.287% | -6.653% |

## Actual Pine color transitions to less intense shades
Events: **1592**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1591 | 50.0% | +0.015% | +1.077% | -1.103% |
| 12h | 1591 | 50.3% | +0.001% | +1.548% | -1.609% |
| 24h | 1588 | 50.6% | -0.027% | +2.249% | -2.370% |
| 48h | 1584 | 50.6% | -0.067% | +3.286% | -3.514% |
| 72h | 1579 | 52.5% | +0.037% | +4.086% | -4.324% |
| 120h | 1572 | 51.0% | -0.123% | +5.399% | -5.533% |
| 168h | 1564 | 51.0% | -0.171% | +6.333% | -6.499% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
