# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-11T17:00:00+00:00; **9870** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1399**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1397 | 50.7% | +0.037% | +1.083% | -1.084% |
| 12h | 1396 | 50.6% | +0.019% | +1.551% | -1.588% |
| 24h | 1393 | 51.3% | +0.000% | +2.262% | -2.326% |
| 48h | 1390 | 51.0% | -0.022% | +3.289% | -3.446% |
| 72h | 1387 | 52.9% | +0.061% | +4.084% | -4.270% |
| 120h | 1379 | 51.5% | -0.103% | +5.401% | -5.501% |
| 168h | 1376 | 51.0% | -0.130% | +6.357% | -6.470% |

## All fading bars
Events: **5507**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5504 | 49.8% | -0.006% | +1.097% | -1.146% |
| 12h | 5500 | 49.1% | -0.044% | +1.561% | -1.688% |
| 24h | 5494 | 50.3% | -0.056% | +2.256% | -2.487% |
| 48h | 5476 | 50.6% | -0.058% | +3.288% | -3.627% |
| 72h | 5464 | 52.6% | +0.013% | +4.105% | -4.385% |
| 120h | 5438 | 50.2% | -0.166% | +5.371% | -5.629% |
| 168h | 5406 | 51.6% | -0.323% | +6.259% | -6.660% |

## Actual Pine color transitions to less intense shades
Events: **1585**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1583 | 50.0% | +0.015% | +1.080% | -1.105% |
| 12h | 1582 | 50.3% | +0.001% | +1.552% | -1.610% |
| 24h | 1579 | 50.5% | -0.029% | +2.253% | -2.372% |
| 48h | 1575 | 50.3% | -0.080% | +3.285% | -3.522% |
| 72h | 1572 | 52.3% | +0.031% | +4.080% | -4.333% |
| 120h | 1564 | 50.9% | -0.131% | +5.399% | -5.540% |
| 168h | 1559 | 51.0% | -0.179% | +6.328% | -6.492% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
