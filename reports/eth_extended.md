# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-23T07:00:00+00:00; **10148** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1435**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1434 | 50.7% | +0.028% | +1.084% | -1.097% |
| 12h | 1433 | 50.3% | +0.006% | +1.555% | -1.610% |
| 24h | 1431 | 51.0% | -0.007% | +2.265% | -2.344% |
| 48h | 1428 | 51.3% | -0.021% | +3.302% | -3.463% |
| 72h | 1423 | 53.4% | +0.100% | +4.130% | -4.270% |
| 120h | 1420 | 51.5% | -0.087% | +5.455% | -5.510% |
| 168h | 1417 | 50.8% | -0.137% | +6.406% | -6.511% |

## All fading bars
Events: **5679**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5676 | 49.9% | -0.003% | +1.110% | -1.153% |
| 12h | 5672 | 49.1% | -0.035% | +1.583% | -1.697% |
| 24h | 5661 | 50.2% | -0.070% | +2.280% | -2.506% |
| 48h | 5648 | 50.9% | -0.038% | +3.324% | -3.647% |
| 72h | 5634 | 53.0% | +0.048% | +4.169% | -4.391% |
| 120h | 5605 | 50.3% | -0.130% | +5.436% | -5.639% |
| 168h | 5574 | 51.7% | -0.294% | +6.336% | -6.677% |

## Actual Pine color transitions to less intense shades
Events: **1628**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1627 | 50.1% | +0.010% | +1.084% | -1.114% |
| 12h | 1625 | 50.1% | -0.009% | +1.559% | -1.628% |
| 24h | 1623 | 50.3% | -0.040% | +2.260% | -2.390% |
| 48h | 1620 | 50.6% | -0.083% | +3.301% | -3.543% |
| 72h | 1615 | 52.7% | +0.062% | +4.126% | -4.341% |
| 120h | 1610 | 51.0% | -0.111% | +5.454% | -5.555% |
| 168h | 1606 | 50.9% | -0.180% | +6.382% | -6.536% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
