# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-22T08:00:00+00:00; **10125** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1432**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1431 | 50.7% | +0.031% | +1.083% | -1.091% |
| 12h | 1430 | 50.3% | +0.007% | +1.553% | -1.605% |
| 24h | 1428 | 51.1% | -0.009% | +2.264% | -2.344% |
| 48h | 1423 | 51.3% | -0.017% | +3.307% | -3.454% |
| 72h | 1422 | 53.4% | +0.101% | +4.131% | -4.269% |
| 120h | 1419 | 51.5% | -0.087% | +5.455% | -5.509% |
| 168h | 1415 | 50.9% | -0.126% | +6.405% | -6.502% |

## All fading bars
Events: **5662**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5660 | 49.9% | -0.001% | +1.109% | -1.149% |
| 12h | 5654 | 49.1% | -0.037% | +1.577% | -1.692% |
| 24h | 5648 | 50.1% | -0.073% | +2.275% | -2.505% |
| 48h | 5635 | 51.0% | -0.030% | +3.327% | -3.641% |
| 72h | 5614 | 52.9% | +0.037% | +4.161% | -4.398% |
| 120h | 5588 | 50.4% | -0.117% | +5.446% | -5.627% |
| 168h | 5554 | 51.7% | -0.288% | +6.321% | -6.665% |

## Actual Pine color transitions to less intense shades
Events: **1624**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1623 | 50.1% | +0.011% | +1.082% | -1.110% |
| 12h | 1622 | 50.1% | -0.008% | +1.558% | -1.624% |
| 24h | 1620 | 50.3% | -0.041% | +2.259% | -2.390% |
| 48h | 1615 | 50.6% | -0.079% | +3.305% | -3.536% |
| 72h | 1612 | 52.7% | +0.060% | +4.126% | -4.340% |
| 120h | 1608 | 51.0% | -0.107% | +5.455% | -5.552% |
| 168h | 1602 | 50.9% | -0.167% | +6.375% | -6.524% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
