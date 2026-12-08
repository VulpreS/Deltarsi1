# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-08T12:00:00+00:00; **9793** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1386**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1385 | 50.7% | +0.039% | +1.082% | -1.078% |
| 12h | 1384 | 50.7% | +0.019% | +1.549% | -1.584% |
| 24h | 1383 | 51.1% | -0.008% | +2.254% | -2.328% |
| 48h | 1379 | 50.8% | -0.033% | +3.272% | -3.449% |
| 72h | 1377 | 52.9% | +0.060% | +4.071% | -4.269% |
| 120h | 1373 | 51.4% | -0.122% | +5.367% | -5.492% |
| 168h | 1366 | 51.1% | -0.115% | +6.326% | -6.406% |

## All fading bars
Events: **5463**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5460 | 49.8% | -0.008% | +1.093% | -1.143% |
| 12h | 5455 | 49.0% | -0.047% | +1.557% | -1.687% |
| 24h | 5449 | 50.2% | -0.069% | +2.245% | -2.492% |
| 48h | 5435 | 50.4% | -0.064% | +3.274% | -3.629% |
| 72h | 5416 | 52.6% | +0.003% | +4.078% | -4.390% |
| 120h | 5383 | 50.0% | -0.191% | +5.314% | -5.596% |
| 168h | 5358 | 51.7% | -0.312% | +6.217% | -6.589% |

## Actual Pine color transitions to less intense shades
Events: **1571**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1570 | 49.9% | +0.015% | +1.078% | -1.100% |
| 12h | 1569 | 50.3% | -0.001% | +1.549% | -1.608% |
| 24h | 1568 | 50.4% | -0.039% | +2.245% | -2.375% |
| 48h | 1563 | 50.2% | -0.089% | +3.272% | -3.523% |
| 72h | 1561 | 52.3% | +0.033% | +4.070% | -4.331% |
| 120h | 1554 | 50.8% | -0.149% | +5.359% | -5.518% |
| 168h | 1546 | 51.0% | -0.177% | +6.279% | -6.433% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
