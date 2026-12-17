---
name: portfolio-allocation
description: Split capital across strategies or assets with risk in mind.
---

# Portfolio Allocation

## Methods
- Equal weight: the baseline to beat.
- Inverse volatility: weight each sleeve by 1 / its volatility.
- Risk parity: equalise each sleeve's contribution to total risk.
## Steps
1. Estimate volatility and correlation from a trailing window.
2. Rebalance on a schedule with a tolerance band.
3. Compare against equal weight net of costs.
## Pitfalls
- Correlations rise in a crisis. Stress with correlation set to 1.
