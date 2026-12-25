# ETHUSDT 1H — extended DeltaRSI study

Period: 2025-10-26T12:00:00+00:00 to 2026-12-25T08:00:00+00:00; **10197** closed candles.

Original SMA21 → Wilder RSI12 → EMA7 → mirrored signed log delta.
For positive delta, fade implies hypothetical short; negative delta implies hypothetical long.
Entry is the close of the fading candle; returns are directional close-to-close.
MFE and MAE use subsequent hourly highs/lows, with no assumed intrabar execution order.

## First fading bar after a growing bar
Events: **1438**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1438 | 50.8% | +0.028% | +1.085% | -1.096% |
| 12h | 1437 | 50.4% | +0.010% | +1.559% | -1.608% |
| 24h | 1436 | 51.0% | -0.005% | +2.271% | -2.345% |
| 48h | 1435 | 51.4% | -0.020% | +3.311% | -3.464% |
| 72h | 1432 | 53.4% | +0.112% | +4.137% | -4.271% |
| 120h | 1423 | 51.7% | -0.082% | +5.458% | -5.505% |
| 168h | 1420 | 50.8% | -0.139% | +6.409% | -6.512% |

## All fading bars
Events: **5711**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 5706 | 49.9% | -0.002% | +1.111% | -1.152% |
| 12h | 5701 | 49.1% | -0.032% | +1.587% | -1.694% |
| 24h | 5697 | 50.2% | -0.071% | +2.289% | -2.507% |
| 48h | 5680 | 51.0% | -0.032% | +3.334% | -3.647% |
| 72h | 5662 | 53.0% | +0.056% | +4.174% | -4.391% |
| 120h | 5635 | 50.4% | -0.129% | +5.441% | -5.627% |
| 168h | 5606 | 51.6% | -0.302% | +6.340% | -6.682% |

## Actual Pine color transitions to less intense shades
Events: **1631**.

| Horizon | N | Win rate | Mean close return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 1631 | 50.2% | +0.009% | +1.085% | -1.113% |
| 12h | 1630 | 50.2% | -0.004% | +1.564% | -1.625% |
| 24h | 1629 | 50.3% | -0.037% | +2.267% | -2.390% |
| 48h | 1628 | 50.7% | -0.082% | +3.309% | -3.545% |
| 72h | 1624 | 52.7% | +0.073% | +4.132% | -4.340% |
| 120h | 1615 | 51.1% | -0.106% | +5.457% | -5.547% |
| 168h | 1610 | 50.8% | -0.185% | +6.383% | -6.539% |

## Important limitations
- Event study, not trade-by-trade PnL: events can overlap and cluster.
- No commissions, spread, funding, slippage or liquidation.
- Mean MFE and mean MAE are separate extrema; their ordering is unknown.
- No wave-number stratification yet; color transitions and fading are evaluated separately.
- The mirrored-log delta has discontinuities and can produce misleadingly low values near RSI 50.
- A 365-day sample still requires out-of-sample testing before drawing trading conclusions.
