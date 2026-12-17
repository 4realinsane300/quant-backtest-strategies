---
name: execution-algos
description: Split a large order so it moves the price less.
---

# Execution Algos

## Methods
- TWAP: equal slices over a window.
- VWAP: slices follow the expected volume curve.
- Limit-first: rest a limit order, cross the spread only after a timeout.
## Steps
1. Measure slippage against the arrival price.
2. Set a maximum participation rate in volume.
3. Paper mode only unless a human has approved live trading.
## Pitfalls
- Backtests assume you fill at the close. You will not.
