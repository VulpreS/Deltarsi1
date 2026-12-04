# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-04T02:00:00+00:00; **9687** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1374**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1374 | 50.5% | +0.035% | +1.072% | -1.074% |
| 12h | 1374 | 50.6% | +0.019% | +1.539% | -1.572% |
| 24h | 1372 | 51.1% | -0.028% | +2.221% | -2.311% |
| 48h | 1368 | 50.8% | -0.028% | +3.236% | -3.402% |
| 72h | 1365 | 52.9% | +0.099% | +4.023% | -4.192% |
| 120h | 1356 | 51.6% | -0.078% | +5.322% | -5.378% |
| 168h | 1351 | 51.3% | -0.056% | +6.278% | -6.296% |

## All fading bars
Events: **5396**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5391 | 49.7% | -0.003% | +1.082% | -1.124% |
| 12h | 5385 | 49.0% | -0.058% | +1.524% | -1.661% |
| 24h | 5382 | 50.1% | -0.100% | +2.194% | -2.458% |
| 48h | 5368 | 50.4% | -0.059% | +3.211% | -3.557% |
| 72h | 5357 | 52.6% | +0.042% | +4.028% | -4.292% |
| 120h | 5333 | 50.0% | -0.189% | +5.256% | -5.524% |
| 168h | 5306 | 51.9% | -0.249% | +6.178% | -6.496% |

## Actual Pine color transitions to less intense shades
Events: **1556**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1556 | 49.8% | +0.017% | +1.070% | -1.088% |
| 12h | 1555 | 50.3% | -0.001% | +1.531% | -1.589% |
| 24h | 1553 | 50.4% | -0.060% | +2.207% | -2.351% |
| 48h | 1549 | 50.2% | -0.085% | +3.225% | -3.467% |
| 72h | 1545 | 52.2% | +0.062% | +4.009% | -4.251% |
| 120h | 1536 | 51.0% | -0.119% | +5.306% | -5.421% |
| 168h | 1530 | 51.2% | -0.122% | +6.238% | -6.333% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
