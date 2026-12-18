# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-18T07:00:00+00:00; **10028** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1420**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1420 | 50.7% | +0.033% | +1.083% | -1.088% |
| 12h | 1420 | 50.5% | +0.011% | +1.551% | -1.599% |
| 24h | 1418 | 51.3% | +0.003% | +2.264% | -2.333% |
| 48h | 1417 | 51.3% | -0.015% | +3.297% | -3.449% |
| 72h | 1415 | 53.5% | +0.107% | +4.113% | -4.261% |
| 120h | 1405 | 51.5% | -0.108% | +5.411% | -5.486% |
| 168h | 1396 | 50.9% | -0.111% | +6.363% | -6.468% |

## All fading bars
Events: **5605**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5599 | 49.8% | -0.001% | +1.106% | -1.147% |
| 12h | 5593 | 49.2% | -0.035% | +1.572% | -1.689% |
| 24h | 5587 | 50.3% | -0.054% | +2.274% | -2.489% |
| 48h | 5574 | 50.9% | -0.042% | +3.301% | -3.632% |
| 72h | 5553 | 53.0% | +0.043% | +4.127% | -4.371% |
| 120h | 5528 | 50.2% | -0.159% | +5.382% | -5.610% |
| 168h | 5501 | 51.8% | -0.279% | +6.290% | -6.643% |

## Actual Pine color transitions to less intense shades
Events: **1610**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1610 | 50.0% | +0.013% | +1.083% | -1.108% |
| 12h | 1609 | 50.2% | -0.006% | +1.554% | -1.620% |
| 24h | 1607 | 50.5% | -0.029% | +2.258% | -2.380% |
| 48h | 1606 | 50.6% | -0.074% | +3.295% | -3.529% |
| 72h | 1602 | 52.8% | +0.071% | +4.105% | -4.327% |
| 120h | 1591 | 50.9% | -0.132% | +5.409% | -5.523% |
| 168h | 1582 | 50.9% | -0.156% | +6.337% | -6.491% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
