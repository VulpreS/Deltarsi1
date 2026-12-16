# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-16T12:00:00+00:00; **9985** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1417**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1417 | 50.7% | +0.034% | +1.081% | -1.086% |
| 12h | 1416 | 50.4% | +0.004% | +1.543% | -1.598% |
| 24h | 1415 | 51.2% | -0.008% | +2.250% | -2.337% |
| 48h | 1411 | 51.5% | +0.004% | +3.297% | -3.431% |
| 72h | 1406 | 53.4% | +0.089% | +4.100% | -4.245% |
| 120h | 1397 | 51.5% | -0.096% | +5.395% | -5.488% |
| 168h | 1389 | 50.9% | -0.129% | +6.361% | -6.465% |

## All fading bars
Events: **5576**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5573 | 49.7% | -0.007% | +1.099% | -1.147% |
| 12h | 5569 | 49.0% | -0.047% | +1.559% | -1.690% |
| 24h | 5558 | 50.3% | -0.064% | +2.249% | -2.493% |
| 48h | 5546 | 50.9% | -0.042% | +3.292% | -3.616% |
| 72h | 5531 | 53.0% | +0.037% | +4.121% | -4.359% |
| 120h | 5505 | 50.3% | -0.154% | +5.369% | -5.613% |
| 168h | 5474 | 51.6% | -0.301% | +6.281% | -6.649% |

## Actual Pine color transitions to less intense shades
Events: **1606**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1606 | 49.9% | +0.011% | +1.079% | -1.107% |
| 12h | 1605 | 50.1% | -0.012% | +1.547% | -1.619% |
| 24h | 1603 | 50.4% | -0.041% | +2.242% | -2.384% |
| 48h | 1598 | 50.8% | -0.056% | +3.292% | -3.509% |
| 72h | 1592 | 52.8% | +0.058% | +4.096% | -4.308% |
| 120h | 1583 | 51.0% | -0.122% | +5.394% | -5.525% |
| 168h | 1574 | 50.9% | -0.178% | +6.331% | -6.493% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
