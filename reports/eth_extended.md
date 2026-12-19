# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-19T07:00:00+00:00; **10052** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1422**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1421 | 50.7% | +0.035% | +1.085% | -1.088% |
| 12h | 1421 | 50.5% | +0.015% | +1.556% | -1.599% |
| 24h | 1420 | 51.2% | +0.001% | +2.264% | -2.336% |
| 48h | 1418 | 51.3% | -0.007% | +3.303% | -3.447% |
| 72h | 1417 | 53.4% | +0.095% | +4.117% | -4.269% |
| 120h | 1410 | 51.4% | -0.108% | +5.429% | -5.484% |
| 168h | 1401 | 51.0% | -0.109% | +6.362% | -6.478% |

## All fading bars
Events: **5613**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5612 | 49.9% | +0.001% | +1.108% | -1.147% |
| 12h | 5612 | 49.2% | -0.033% | +1.578% | -1.691% |
| 24h | 5605 | 50.2% | -0.069% | +2.273% | -2.503% |
| 48h | 5587 | 51.0% | -0.020% | +3.321% | -3.627% |
| 72h | 5574 | 53.0% | +0.034% | +4.140% | -4.387% |
| 120h | 5543 | 50.3% | -0.154% | +5.394% | -5.612% |
| 168h | 5515 | 51.8% | -0.278% | +6.289% | -6.651% |

## Actual Pine color transitions to less intense shades
Events: **1612**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1611 | 50.0% | +0.014% | +1.084% | -1.108% |
| 12h | 1611 | 50.2% | -0.001% | +1.559% | -1.619% |
| 24h | 1610 | 50.4% | -0.033% | +2.259% | -2.384% |
| 48h | 1607 | 50.7% | -0.067% | +3.301% | -3.527% |
| 72h | 1606 | 52.7% | +0.057% | +4.113% | -4.338% |
| 120h | 1597 | 50.9% | -0.128% | +5.425% | -5.525% |
| 168h | 1587 | 51.0% | -0.153% | +6.336% | -6.500% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
