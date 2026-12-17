# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-17T07:00:00+00:00; **10004** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1418**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1418 | 50.7% | +0.035% | +1.082% | -1.085% |
| 12h | 1418 | 50.5% | +0.013% | +1.550% | -1.596% |
| 24h | 1417 | 51.2% | -0.005% | +2.257% | -2.335% |
| 48h | 1415 | 51.4% | -0.010% | +3.291% | -3.444% |
| 72h | 1410 | 53.5% | +0.104% | +4.114% | -4.243% |
| 120h | 1401 | 51.5% | -0.110% | +5.396% | -5.494% |
| 168h | 1392 | 51.0% | -0.111% | +6.372% | -6.456% |

## All fading bars
Events: **5587**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5584 | 49.8% | -0.002% | +1.103% | -1.145% |
| 12h | 5578 | 49.1% | -0.041% | +1.565% | -1.688% |
| 24h | 5574 | 50.2% | -0.066% | +2.257% | -2.493% |
| 48h | 5553 | 50.9% | -0.044% | +3.291% | -3.619% |
| 72h | 5543 | 53.0% | +0.040% | +4.125% | -4.364% |
| 120h | 5515 | 50.2% | -0.161% | +5.369% | -5.616% |
| 168h | 5488 | 51.7% | -0.281% | +6.296% | -6.635% |

## Actual Pine color transitions to less intense shades
Events: **1607**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1607 | 50.0% | +0.013% | +1.080% | -1.106% |
| 12h | 1607 | 50.2% | -0.005% | +1.553% | -1.617% |
| 24h | 1606 | 50.5% | -0.036% | +2.252% | -2.381% |
| 48h | 1602 | 50.7% | -0.069% | +3.287% | -3.521% |
| 72h | 1597 | 52.8% | +0.068% | +4.106% | -4.311% |
| 120h | 1587 | 50.9% | -0.134% | +5.395% | -5.530% |
| 168h | 1578 | 51.0% | -0.155% | +6.345% | -6.481% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
