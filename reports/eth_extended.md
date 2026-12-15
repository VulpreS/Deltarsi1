# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-15T20:00:00+00:00; **9969** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1416**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1415 | 50.6% | +0.032% | +1.078% | -1.087% |
| 12h | 1415 | 50.4% | +0.003% | +1.543% | -1.599% |
| 24h | 1414 | 51.1% | -0.009% | +2.249% | -2.337% |
| 48h | 1408 | 51.5% | +0.009% | +3.296% | -3.426% |
| 72h | 1404 | 53.3% | +0.081% | +4.095% | -4.249% |
| 120h | 1393 | 51.7% | -0.084% | +5.402% | -5.483% |
| 168h | 1388 | 50.9% | -0.127% | +6.361% | -6.466% |

## All fading bars
Events: **5565**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5560 | 49.7% | -0.008% | +1.096% | -1.147% |
| 12h | 5554 | 49.0% | -0.050% | +1.557% | -1.692% |
| 24h | 5549 | 50.2% | -0.065% | +2.248% | -2.494% |
| 48h | 5534 | 50.9% | -0.036% | +3.293% | -3.609% |
| 72h | 5522 | 52.9% | +0.028% | +4.114% | -4.363% |
| 120h | 5496 | 50.3% | -0.147% | +5.373% | -5.610% |
| 168h | 5467 | 51.7% | -0.296% | +6.280% | -6.649% |

## Actual Pine color transitions to less intense shades
Events: **1604**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1603 | 49.9% | +0.010% | +1.076% | -1.108% |
| 12h | 1602 | 50.1% | -0.015% | +1.545% | -1.621% |
| 24h | 1601 | 50.4% | -0.042% | +2.241% | -2.385% |
| 48h | 1594 | 50.8% | -0.049% | +3.293% | -3.502% |
| 72h | 1590 | 52.7% | +0.051% | +4.091% | -4.312% |
| 120h | 1579 | 51.1% | -0.111% | +5.400% | -5.521% |
| 168h | 1573 | 50.9% | -0.176% | +6.330% | -6.493% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
