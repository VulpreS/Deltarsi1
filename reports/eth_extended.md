# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-02T23:00:00+00:00; **9660** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1372**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1370 | 50.6% | +0.040% | +1.070% | -1.068% |
| 12h | 1369 | 50.6% | +0.018% | +1.532% | -1.563% |
| 24h | 1367 | 51.2% | -0.016% | +2.218% | -2.294% |
| 48h | 1364 | 50.8% | -0.031% | +3.230% | -3.401% |
| 72h | 1361 | 53.0% | +0.102% | +4.022% | -4.177% |
| 120h | 1353 | 51.7% | -0.071% | +5.323% | -5.371% |
| 168h | 1347 | 51.2% | -0.072% | +6.271% | -6.298% |

## All fading bars
Events: **5382**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5379 | 49.7% | -0.004% | +1.078% | -1.122% |
| 12h | 5375 | 49.0% | -0.057% | +1.522% | -1.658% |
| 24h | 5367 | 50.2% | -0.087% | +2.196% | -2.444% |
| 48h | 5356 | 50.3% | -0.067% | +3.196% | -3.561% |
| 72h | 5344 | 52.6% | +0.039% | +4.023% | -4.284% |
| 120h | 5315 | 50.2% | -0.175% | +5.258% | -5.511% |
| 168h | 5288 | 51.8% | -0.263% | +6.167% | -6.503% |

## Actual Pine color transitions to less intense shades
Events: **1553**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1551 | 49.8% | +0.020% | +1.065% | -1.083% |
| 12h | 1550 | 50.3% | -0.003% | +1.524% | -1.581% |
| 24h | 1548 | 50.5% | -0.049% | +2.204% | -2.336% |
| 48h | 1544 | 50.1% | -0.091% | +3.214% | -3.467% |
| 72h | 1541 | 52.3% | +0.065% | +4.008% | -4.239% |
| 120h | 1533 | 51.1% | -0.114% | +5.307% | -5.415% |
| 168h | 1525 | 51.1% | -0.137% | +6.232% | -6.337% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
