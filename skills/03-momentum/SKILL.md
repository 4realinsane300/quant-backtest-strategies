---
name: momentum
description: Rank or time-filter assets by recent return and hold what is strong.
---

# Momentum

## Variants
- Time-series: long when the asset's own return over `lookback` bars is positive.
- Cross-sectional: rank a universe by trailing return, hold the top slice, skip the most recent bar or month to avoid short-term reversal.
## Steps
1. Pick lookbacks from a coarse list (30, 60, 90, 120, 180 bars).
2. Rebalance on a fixed schedule, not on a whim.
3. Report turnover and net-of-cost returns.
## Pitfalls
- Momentum crashes at sharp reversals. Show the worst drawdown window.
- Do not choose the lookback with the best backtest and call it the model.
