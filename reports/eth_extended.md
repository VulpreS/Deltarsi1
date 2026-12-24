# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-24T07:00:00+00:00; **10172** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1436**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1436 | 50.8% | +0.028% | +1.084% | -1.096% |
| 12h | 1435 | 50.4% | +0.008% | +1.557% | -1.609% |
| 24h | 1435 | 51.0% | -0.006% | +2.269% | -2.347% |
| 48h | 1431 | 51.4% | -0.017% | +3.310% | -3.461% |
| 72h | 1428 | 53.3% | +0.096% | +4.126% | -4.276% |
| 120h | 1422 | 51.6% | -0.084% | +5.459% | -5.504% |
| 168h | 1418 | 50.8% | -0.128% | +6.415% | -6.507% |

## All fading bars
Events: **5697**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5695 | 49.9% | -0.002% | +1.111% | -1.151% |
| 12h | 5689 | 49.1% | -0.035% | +1.584% | -1.695% |
| 24h | 5679 | 50.2% | -0.068% | +2.287% | -2.506% |
| 48h | 5661 | 51.0% | -0.033% | +3.331% | -3.645% |
| 72h | 5648 | 52.9% | +0.044% | +4.165% | -4.395% |
| 120h | 5613 | 50.4% | -0.130% | +5.437% | -5.637% |
| 168h | 5587 | 51.8% | -0.275% | +6.355% | -6.667% |

## Actual Pine color transitions to less intense shades
Events: **1629**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1629 | 50.2% | +0.010% | +1.084% | -1.114% |
| 12h | 1628 | 50.2% | -0.006% | +1.562% | -1.627% |
| 24h | 1628 | 50.3% | -0.038% | +2.265% | -2.391% |
| 48h | 1623 | 50.7% | -0.079% | +3.307% | -3.541% |
| 72h | 1620 | 52.6% | +0.059% | +4.123% | -4.346% |
| 120h | 1612 | 51.1% | -0.108% | +5.457% | -5.549% |
| 168h | 1607 | 50.9% | -0.172% | +6.389% | -6.532% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
