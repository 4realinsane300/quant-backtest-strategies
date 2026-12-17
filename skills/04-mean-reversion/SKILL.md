---
name: mean-reversion
description: Buy stretched moves and exit near the average; test whether it survives costs.
---

# Mean Reversion

## Variants
- RSI below a low threshold, exit when it recovers to the middle.
- Close under the lower Bollinger band, exit at the mean.
## Steps
1. State the holding period you expect (days, not minutes).
2. Add a time stop. If the trade has not reverted in N bars, close it.
3. Compare with trend rules on the same data and the same costs.
## Pitfalls
- It is picking up pennies in front of a trend. One long move against you erases many small wins.
- Never average down without a hard limit.
