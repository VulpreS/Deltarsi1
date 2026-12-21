# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-21T08:00:00+00:00; **10101** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1428**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1427 | 50.7% | +0.031% | +1.083% | -1.091% |
| 12h | 1425 | 50.5% | +0.014% | +1.556% | -1.601% |
| 24h | 1423 | 51.2% | +0.005% | +2.270% | -2.334% |
| 48h | 1422 | 51.3% | -0.013% | +3.307% | -3.452% |
| 72h | 1420 | 53.4% | +0.095% | +4.125% | -4.274% |
| 120h | 1417 | 51.5% | -0.091% | +5.450% | -5.508% |
| 168h | 1410 | 50.7% | -0.138% | +6.390% | -6.492% |

## All fading bars
Events: **5648**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5646 | 49.9% | +0.001% | +1.109% | -1.147% |
| 12h | 5644 | 49.2% | -0.034% | +1.579% | -1.690% |
| 24h | 5635 | 50.3% | -0.064% | +2.278% | -2.500% |
| 48h | 5614 | 50.9% | -0.041% | +3.320% | -3.645% |
| 72h | 5606 | 52.9% | +0.035% | +4.157% | -4.402% |
| 120h | 5575 | 50.3% | -0.131% | +5.426% | -5.634% |
| 168h | 5544 | 51.6% | -0.297% | +6.310% | -6.663% |

## Actual Pine color transitions to less intense shades
Events: **1620**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1619 | 50.1% | +0.012% | +1.083% | -1.109% |
| 12h | 1617 | 50.3% | -0.002% | +1.561% | -1.620% |
| 24h | 1615 | 50.5% | -0.029% | +2.264% | -2.382% |
| 48h | 1612 | 50.6% | -0.075% | +3.305% | -3.534% |
| 72h | 1610 | 52.7% | +0.055% | +4.120% | -4.345% |
| 120h | 1606 | 51.0% | -0.110% | +5.450% | -5.551% |
| 168h | 1597 | 50.8% | -0.178% | +6.362% | -6.516% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
