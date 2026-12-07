# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-07T10:00:00+00:00; **9767** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1383**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1381 | 50.5% | +0.034% | +1.078% | -1.079% |
| 12h | 1381 | 50.5% | +0.014% | +1.545% | -1.585% |
| 24h | 1379 | 51.1% | -0.012% | +2.250% | -2.326% |
| 48h | 1377 | 50.8% | -0.039% | +3.264% | -3.446% |
| 72h | 1376 | 52.8% | +0.058% | +4.067% | -4.264% |
| 120h | 1368 | 51.5% | -0.094% | +5.367% | -5.436% |
| 168h | 1362 | 51.2% | -0.097% | +6.316% | -6.369% |

## All fading bars
Events: **5447**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5444 | 49.7% | -0.010% | +1.092% | -1.143% |
| 12h | 5441 | 49.0% | -0.050% | +1.555% | -1.686% |
| 24h | 5433 | 50.2% | -0.068% | +2.246% | -2.486% |
| 48h | 5415 | 50.3% | -0.088% | +3.245% | -3.633% |
| 72h | 5402 | 52.4% | -0.009% | +4.056% | -4.380% |
| 120h | 5374 | 50.1% | -0.174% | +5.318% | -5.567% |
| 168h | 5348 | 51.8% | -0.303% | +6.208% | -6.567% |

## Actual Pine color transitions to less intense shades
Events: **1568**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1566 | 49.8% | +0.012% | +1.074% | -1.101% |
| 12h | 1566 | 50.2% | -0.005% | +1.545% | -1.609% |
| 24h | 1563 | 50.4% | -0.041% | +2.244% | -2.370% |
| 48h | 1561 | 50.2% | -0.094% | +3.265% | -3.521% |
| 72h | 1559 | 52.2% | +0.029% | +4.064% | -4.322% |
| 120h | 1549 | 50.9% | -0.124% | +5.359% | -5.469% |
| 168h | 1542 | 51.1% | -0.162% | +6.270% | -6.400% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
