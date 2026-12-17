---
name: risk-limits
description: Hard limits that stop the process, written before the first trade.
---

# Risk Limits

## Limits to set
- Max position size, max total exposure, max leverage.
- Max daily loss and max drawdown from peak. Hitting it flattens everything and pauses.
- Max trades per day and a kill switch for stale or missing data.
## Steps
1. Write the limits in a file the strategy reads.
2. Check every order against them before it is sent.
3. Log every breach.
## Pitfalls
- Limits you can override in the moment are not limits.
