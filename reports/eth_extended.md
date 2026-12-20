# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-20T07:00:00+00:00; **10076** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1423**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1422 | 50.8% | +0.035% | +1.085% | -1.088% |
| 12h | 1422 | 50.6% | +0.017% | +1.557% | -1.598% |
| 24h | 1422 | 51.3% | +0.007% | +2.269% | -2.334% |
| 48h | 1420 | 51.3% | -0.018% | +3.302% | -3.456% |
| 72h | 1418 | 53.5% | +0.105% | +4.127% | -4.266% |
| 120h | 1415 | 51.6% | -0.079% | +5.447% | -5.497% |
| 168h | 1405 | 50.8% | -0.126% | +6.375% | -6.484% |

## All fading bars
Events: **5634**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5631 | 50.0% | +0.002% | +1.109% | -1.145% |
| 12h | 5625 | 49.2% | -0.032% | +1.578% | -1.689% |
| 24h | 5613 | 50.2% | -0.066% | +2.277% | -2.502% |
| 48h | 5605 | 50.8% | -0.045% | +3.317% | -3.648% |
| 72h | 5587 | 53.1% | +0.055% | +4.164% | -4.383% |
| 120h | 5553 | 50.4% | -0.136% | +5.406% | -5.617% |
| 168h | 5528 | 51.6% | -0.292% | +6.300% | -6.655% |

## Actual Pine color transitions to less intense shades
Events: **1615**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1613 | 50.1% | +0.015% | +1.084% | -1.107% |
| 12h | 1613 | 50.3% | +0.000% | +1.561% | -1.617% |
| 24h | 1612 | 50.5% | -0.028% | +2.264% | -2.382% |
| 48h | 1610 | 50.6% | -0.080% | +3.300% | -3.538% |
| 72h | 1607 | 52.8% | +0.067% | +4.122% | -4.335% |
| 120h | 1602 | 51.1% | -0.102% | +5.441% | -5.536% |
| 168h | 1591 | 50.8% | -0.168% | +6.348% | -6.505% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
