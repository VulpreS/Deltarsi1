# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-01T18:00:00+00:00; **9631** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1367**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1366 | 50.6% | +0.040% | +1.069% | -1.069% |
| 12h | 1366 | 50.6% | +0.017% | +1.531% | -1.564% |
| 24h | 1363 | 51.1% | -0.018% | +2.216% | -2.297% |
| 48h | 1360 | 50.9% | -0.031% | +3.228% | -3.404% |
| 72h | 1354 | 52.9% | +0.098% | +4.021% | -4.184% |
| 120h | 1350 | 51.7% | -0.073% | +5.325% | -5.376% |
| 168h | 1343 | 51.1% | -0.077% | +6.271% | -6.308% |

## All fading bars
Events: **5363**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5358 | 49.6% | -0.005% | +1.076% | -1.123% |
| 12h | 5358 | 49.0% | -0.059% | +1.522% | -1.661% |
| 24h | 5353 | 50.1% | -0.090% | +2.194% | -2.448% |
| 48h | 5339 | 50.4% | -0.067% | +3.196% | -3.562% |
| 72h | 5328 | 52.5% | +0.036% | +4.024% | -4.288% |
| 120h | 5301 | 50.2% | -0.177% | +5.260% | -5.518% |
| 168h | 5271 | 51.7% | -0.267% | +6.169% | -6.512% |

## Actual Pine color transitions to less intense shades
Events: **1548**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1546 | 49.8% | +0.019% | +1.064% | -1.084% |
| 12h | 1546 | 50.3% | -0.004% | +1.523% | -1.583% |
| 24h | 1543 | 50.4% | -0.051% | +2.202% | -2.340% |
| 48h | 1540 | 50.2% | -0.091% | +3.212% | -3.470% |
| 72h | 1534 | 52.2% | +0.061% | +4.007% | -4.245% |
| 120h | 1529 | 51.1% | -0.115% | +5.310% | -5.420% |
| 168h | 1521 | 51.0% | -0.142% | +6.232% | -6.345% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
