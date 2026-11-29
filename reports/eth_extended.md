# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-11-29T09:00:00+00:00; **9574** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1357**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1356 | 50.4% | +0.034% | +1.064% | -1.070% |
| 12h | 1354 | 50.4% | +0.009% | +1.525% | -1.564% |
| 24h | 1354 | 51.0% | -0.023% | +2.212% | -2.298% |
| 48h | 1352 | 50.7% | -0.041% | +3.230% | -3.407% |
| 72h | 1348 | 52.8% | +0.091% | +4.020% | -4.188% |
| 120h | 1342 | 51.6% | -0.074% | +5.324% | -5.387% |
| 168h | 1338 | 50.9% | -0.089% | +6.273% | -6.312% |

## All fading bars
Events: **5336**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5334 | 49.6% | -0.008% | +1.073% | -1.123% |
| 12h | 5331 | 48.8% | -0.064% | +1.517% | -1.661% |
| 24h | 5319 | 50.1% | -0.092% | +2.193% | -2.448% |
| 48h | 5307 | 50.3% | -0.072% | +3.198% | -3.567% |
| 72h | 5294 | 52.4% | +0.025% | +4.022% | -4.295% |
| 120h | 5266 | 50.2% | -0.178% | +5.259% | -5.530% |
| 168h | 5241 | 51.5% | -0.285% | +6.171% | -6.520% |

## Actual Pine color transitions to less intense shades
Events: **1537**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1536 | 49.6% | +0.014% | +1.059% | -1.085% |
| 12h | 1534 | 50.1% | -0.012% | +1.518% | -1.583% |
| 24h | 1534 | 50.3% | -0.057% | +2.198% | -2.341% |
| 48h | 1531 | 50.1% | -0.100% | +3.216% | -3.473% |
| 72h | 1527 | 52.2% | +0.056% | +4.007% | -4.249% |
| 120h | 1520 | 51.0% | -0.118% | +5.308% | -5.432% |
| 168h | 1515 | 50.8% | -0.153% | +6.236% | -6.349% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
