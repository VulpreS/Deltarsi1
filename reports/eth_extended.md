# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-26T07:00:00+00:00; **10220** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1443**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1442 | 50.8% | +0.028% | +1.085% | -1.096% |
| 12h | 1441 | 50.4% | +0.010% | +1.558% | -1.610% |
| 24h | 1438 | 51.0% | -0.006% | +2.271% | -2.347% |
| 48h | 1436 | 51.5% | -0.018% | +3.313% | -3.462% |
| 72h | 1435 | 53.3% | +0.103% | +4.133% | -4.277% |
| 120h | 1428 | 51.8% | -0.073% | +5.459% | -5.506% |
| 168h | 1422 | 50.8% | -0.133% | +6.414% | -6.506% |

## All fading bars
Events: **5721**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5717 | 49.9% | -0.004% | +1.110% | -1.153% |
| 12h | 5715 | 49.1% | -0.035% | +1.585% | -1.697% |
| 24h | 5711 | 50.2% | -0.073% | +2.286% | -2.511% |
| 48h | 5697 | 51.0% | -0.035% | +3.336% | -3.648% |
| 72h | 5679 | 52.9% | +0.057% | +4.177% | -4.393% |
| 120h | 5648 | 50.5% | -0.122% | +5.441% | -5.629% |
| 168h | 5613 | 51.7% | -0.295% | +6.344% | -6.677% |

## Actual Pine color transitions to less intense shades
Events: **1636**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1635 | 50.2% | +0.010% | +1.085% | -1.114% |
| 12h | 1634 | 50.2% | -0.004% | +1.563% | -1.627% |
| 24h | 1631 | 50.3% | -0.038% | +2.266% | -2.391% |
| 48h | 1629 | 50.7% | -0.080% | +3.311% | -3.543% |
| 72h | 1628 | 52.6% | +0.064% | +4.129% | -4.347% |
| 120h | 1620 | 51.2% | -0.098% | +5.458% | -5.548% |
| 168h | 1612 | 50.9% | -0.180% | +6.387% | -6.533% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
