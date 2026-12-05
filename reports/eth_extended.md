# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-05T09:00:00+00:00; **9718** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1377**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1377 | 50.5% | +0.037% | +1.074% | -1.074% |
| 12h | 1376 | 50.7% | +0.021% | +1.542% | -1.572% |
| 24h | 1376 | 51.2% | -0.014% | +2.245% | -2.315% |
| 48h | 1373 | 50.7% | -0.048% | +3.233% | -3.432% |
| 72h | 1368 | 52.9% | +0.098% | +4.035% | -4.199% |
| 120h | 1362 | 51.6% | -0.068% | +5.341% | -5.385% |
| 168h | 1354 | 51.3% | -0.065% | +6.280% | -6.307% |

## All fading bars
Events: **5414**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5408 | 49.7% | -0.005% | +1.084% | -1.127% |
| 12h | 5406 | 49.0% | -0.052% | +1.542% | -1.667% |
| 24h | 5401 | 50.0% | -0.105% | +2.210% | -2.474% |
| 48h | 5383 | 50.2% | -0.077% | +3.206% | -3.579% |
| 72h | 5374 | 52.6% | +0.038% | +4.042% | -4.309% |
| 120h | 5347 | 50.1% | -0.173% | +5.275% | -5.526% |
| 168h | 5319 | 51.9% | -0.263% | +6.178% | -6.509% |

## Actual Pine color transitions to less intense shades
Events: **1561**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1560 | 49.9% | +0.020% | +1.072% | -1.089% |
| 12h | 1559 | 50.4% | +0.006% | +1.544% | -1.590% |
| 24h | 1558 | 50.4% | -0.049% | +2.230% | -2.355% |
| 48h | 1554 | 50.1% | -0.103% | +3.223% | -3.492% |
| 72h | 1549 | 52.3% | +0.066% | +4.025% | -4.256% |
| 120h | 1542 | 51.0% | -0.110% | +5.322% | -5.427% |
| 168h | 1534 | 51.2% | -0.133% | +6.238% | -6.346% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
