# ETHUSDT 1H — multi-wave DeltaRSI divergence × liquidity proxy

Dataset: 10197 closed candles, 2025-10-26T12:00:00+00:00 to 2026-12-25T08:00:00+00:00.

## Causal wave rule

- Momentum wave peak is confirmed at the **first fading histogram bar**; entry at that candle close.
- A subsequent same-sign wave must be within 72 hours and separated by a trough at least 15% below the smaller peak.
- Bearish divergence: a higher candle high at momentum peak but a DeltaRSI peak at least 8% lower. Bullish is symmetric using candle lows.
- Waves 2, 3 and 4 are counted from the last qualified same-sign wave. A wave-2 divergence is allowed even if a wave-3/4 divergence does not follow.
- Liquidity proximity: a confirmed historical high/low zone within 0.5% of entry close; sweep: wick crosses zone and closes back inside.
- Zone pivots require three right-hand confirmation candles. Current signals cannot use newly confirmed zones until the following candle.

## Results by group (directional close-to-close, before fees)

### All 2–4 wave divergences: 24 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 24 | 50.0% | +0.268% | +1.258% | -1.206% |
| 12h | 23 | 73.9% | +0.717% | +2.255% | -1.507% |
| 24h | 23 | 69.6% | +0.572% | +3.050% | -1.891% |
| 48h | 23 | 52.2% | +0.693% | +3.743% | -3.141% |
| 72h | 22 | 36.4% | +0.536% | +5.001% | -3.863% |
| 120h | 22 | 59.1% | +1.079% | +5.781% | -4.445% |
| 168h | 22 | 54.5% | +0.356% | +6.973% | -5.033% |

### Wave 2 divergences: 6 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 6 | 33.3% | -0.113% | +1.260% | -1.186% |
| 12h | 6 | 66.7% | +0.545% | +3.193% | -2.238% |
| 24h | 6 | 66.7% | -0.562% | +3.318% | -2.941% |
| 48h | 6 | 33.3% | +0.890% | +4.426% | -4.043% |
| 72h | 6 | 50.0% | +2.283% | +6.979% | -4.156% |
| 120h | 6 | 50.0% | +1.851% | +8.449% | -4.997% |
| 168h | 6 | 66.7% | +0.090% | +8.877% | -6.515% |

### Wave 3 divergences: 8 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 8 | 75.0% | +0.510% | +1.441% | -0.847% |
| 12h | 8 | 75.0% | +0.788% | +2.016% | -0.938% |
| 24h | 8 | 62.5% | +0.600% | +2.780% | -1.130% |
| 48h | 8 | 50.0% | -0.441% | +3.095% | -3.016% |
| 72h | 7 | 14.3% | -1.178% | +3.841% | -4.498% |
| 120h | 7 | 71.4% | +0.615% | +4.802% | -5.063% |
| 168h | 7 | 28.6% | -2.091% | +4.911% | -5.063% |

### Wave 4 divergences: 10 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 10 | 40.0% | +0.304% | +1.111% | -1.506% |
| 12h | 9 | 77.8% | +0.768% | +1.843% | -1.525% |
| 24h | 9 | 77.8% | +1.302% | +3.111% | -1.869% |
| 48h | 9 | 66.7% | +1.569% | +3.863% | -2.652% |
| 72h | 9 | 44.4% | +0.705% | +4.585% | -3.173% |
| 120h | 9 | 55.6% | +0.924% | +4.765% | -3.596% |
| 168h | 9 | 66.7% | +2.436% | +7.307% | -4.022% |

### Divergences near liquidity: 20 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 20 | 50.0% | +0.279% | +1.299% | -1.233% |
| 12h | 19 | 73.7% | +0.742% | +2.292% | -1.599% |
| 24h | 19 | 68.4% | +0.601% | +3.190% | -1.969% |
| 48h | 19 | 47.4% | +0.784% | +3.855% | -3.361% |
| 72h | 18 | 33.3% | +0.701% | +5.332% | -4.087% |
| 120h | 18 | 66.7% | +1.557% | +6.215% | -4.448% |
| 168h | 18 | 55.6% | +0.369% | +7.142% | -5.166% |

### Divergences with sweep: 4 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 4 | 50.0% | +0.224% | +1.178% | -0.689% |
| 12h | 4 | 75.0% | +0.378% | +1.357% | -0.851% |
| 24h | 4 | 100.0% | +1.076% | +2.801% | -0.851% |
| 48h | 4 | 75.0% | +1.305% | +3.115% | -1.627% |
| 72h | 4 | 0.0% | -2.323% | +3.115% | -3.693% |
| 120h | 4 | 75.0% | +0.518% | +3.879% | -4.336% |
| 168h | 4 | 25.0% | -0.739% | +4.499% | -4.336% |

### Divergences near or swept: 21 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 21 | 52.4% | +0.290% | +1.304% | -1.203% |
| 12h | 20 | 75.0% | +0.737% | +2.257% | -1.548% |
| 24h | 20 | 70.0% | +0.594% | +3.148% | -1.901% |
| 48h | 20 | 50.0% | +0.795% | +3.780% | -3.223% |
| 72h | 19 | 31.6% | +0.547% | +5.174% | -4.062% |
| 120h | 19 | 63.2% | +1.431% | +6.066% | -4.471% |
| 168h | 19 | 52.6% | +0.157% | +6.945% | -5.152% |

### Divergences away from liquidity: 3 signals

| Horizon | N | Win rate | Mean return | Mean MFE | Mean MAE |
|---|---:|---:|---:|---:|---:|
| 6h | 3 | 33.3% | +0.113% | +0.935% | -1.228% |
| 12h | 3 | 66.7% | +0.581% | +2.246% | -1.228% |
| 24h | 3 | 66.7% | +0.422% | +2.394% | -1.830% |
| 48h | 3 | 66.7% | +0.008% | +3.496% | -2.600% |
| 72h | 3 | 66.7% | +0.467% | +3.905% | -2.600% |
| 120h | 3 | 33.3% | -1.152% | +3.980% | -4.283% |
| 168h | 3 | 66.7% | +1.613% | +7.152% | -4.283% |

## Most recent qualifying events

| UTC | Direction | Wave | Entry USDT | Delta peak | Near zone | Sweep |
|---|---|---:|---:|---:|---|---|
| 2025-12-07T15:00:00+00:00 | long | 3 | 3027.01 | 32.07 | yes | no |
| 2026-02-03T06:00:00+00:00 | short | 2 | 2320.48 | 31.769 | yes | no |
| 2026-03-02T17:00:00+00:00 | short | 3 | 2041.01 | 26.192 | yes | no |
| 2026-03-19T15:00:00+00:00 | long | 3 | 2118.81 | 24.809 | yes | yes |
| 2026-03-19T17:00:00+00:00 | long | 3 | 2126.96 | 24.272 | no | yes |
| 2026-03-19T19:00:00+00:00 | long | 3 | 2141.19 | 24.73 | yes | no |
| 2026-03-20T01:00:00+00:00 | long | 3 | 2150.88 | 23.677 | yes | no |
| 2026-03-20T07:00:00+00:00 | long | 3 | 2150.54 | 18.172 | yes | yes |
| 2026-03-21T07:00:00+00:00 | short | 4 | 2155.67 | 23.513 | yes | yes |
| 2026-03-21T10:00:00+00:00 | short | 4 | 2154.34 | 26.724 | yes | no |
| 2026-05-13T20:00:00+00:00 | long | 4 | 2263.75 | 17.823 | yes | no |
| 2026-06-09T15:00:00+00:00 | long | 4 | 1636.4 | 48.011 | no | no |
| 2026-07-06T13:00:00+00:00 | long | 2 | 1744.89 | 38.412 | yes | no |
| 2026-07-26T07:00:00+00:00 | short | 2 | 1881.56 | 44.889 | yes | no |
| 2026-08-23T03:00:00+00:00 | long | 4 | 2413.98 | 30.908 | yes | no |
| 2026-09-23T11:00:00+00:00 | long | 4 | 2727.96 | 31.58 | yes | no |
| 2026-09-23T14:00:00+00:00 | long | 4 | 2676.36 | 33.461 | no | no |
| 2026-11-14T12:00:00+00:00 | long | 2 | 1900.06 | 22.52 | yes | no |
| 2026-12-23T05:00:00+00:00 | short | 3 | 1521.91 | 55.301 | yes | no |
| 2026-12-25T02:00:00+00:00 | short | 4 | 1563.58 | 28.54 | yes | no |

## Limitations

- This is a defined, exploratory 2–4-wave interpretation, not a claim that the user's visual wave counting is identical.
- These are stop-liquidity proxies based on historical OHLCV, **not** actual CoinGlass liquidation clusters.
- No commissions, slippage, funding, stop/TP, or intrabar execution-order modeling.
- Overlapping event horizons violate independent-trial assumptions; small groups are unstable.
- Parameters were chosen heuristically and have not been validated out of sample.
- This uses first absolute-magnitude fading, not an exact comparison of Pine rendered RGB shades.
