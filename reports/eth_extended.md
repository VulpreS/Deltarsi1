# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-12T15:00:00+00:00; **9892** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1402**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1401 | 50.7% | +0.038% | +1.082% | -1.082% |
| 12h | 1400 | 50.7% | +0.021% | +1.550% | -1.586% |
| 24h | 1398 | 51.3% | +0.002% | +2.259% | -2.326% |
| 48h | 1393 | 51.0% | -0.018% | +3.290% | -3.443% |
| 72h | 1390 | 53.0% | +0.062% | +4.089% | -4.267% |
| 120h | 1383 | 51.5% | -0.099% | +5.398% | -5.499% |
| 168h | 1378 | 51.1% | -0.117% | +6.368% | -6.470% |

## All fading bars
Events: **5518**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5517 | 49.8% | -0.005% | +1.096% | -1.146% |
| 12h | 5512 | 49.1% | -0.043% | +1.560% | -1.688% |
| 24h | 5506 | 50.3% | -0.056% | +2.253% | -2.488% |
| 48h | 5492 | 50.7% | -0.052% | +3.291% | -3.621% |
| 72h | 5476 | 52.7% | +0.016% | +4.111% | -4.381% |
| 120h | 5452 | 50.1% | -0.166% | +5.367% | -5.629% |
| 168h | 5418 | 51.7% | -0.309% | +6.271% | -6.666% |

## Actual Pine color transitions to less intense shades
Events: **1588**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1587 | 50.0% | +0.016% | +1.079% | -1.104% |
| 12h | 1586 | 50.4% | +0.003% | +1.551% | -1.609% |
| 24h | 1584 | 50.6% | -0.027% | +2.251% | -2.372% |
| 48h | 1579 | 50.4% | -0.073% | +3.288% | -3.517% |
| 72h | 1575 | 52.4% | +0.033% | +4.084% | -4.331% |
| 120h | 1568 | 50.9% | -0.128% | +5.397% | -5.538% |
| 168h | 1562 | 51.1% | -0.165% | +6.340% | -6.496% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
